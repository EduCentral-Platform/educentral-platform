from uuid import UUID

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from educentral.core.errors import AppError


def missing():
    return AppError(status_code=404, code="NOT_FOUND", message="Registro no disponible.")


class StudentRepository:
    def __init__(self, db: Session, tenant: UUID):
        self.db = db
        self.tenant = tenant

    def query(self, sql: str, **values):
        return self.db.execute(text(sql), dict(tenant=self.tenant, **values)).mappings()

    def save(self, sql: str, **values):
        try:
            row = self.query(sql, **values).first()
            if not row:
                raise missing()
            self.db.commit()
            return dict(row)
        except IntegrityError as exc:
            self.db.rollback()
            if exc.orig.sqlstate == "23505":
                raise AppError(
                    status_code=409,
                    code="STUDENT_EXISTS",
                    message="Identificador ya registrado en la institución.",
                ) from exc
            if exc.orig.sqlstate == "23P01":
                raise AppError(
                    status_code=409,
                    code="OVERLAP",
                    message="Ya hay una matrícula en ese intervalo.",
                ) from exc
            raise

    def page(self, sql, limit, offset, **values):
        total = self.query(f"SELECT count(*) AS total FROM ({sql}) AS result", **values).one()[
            "total"
        ]
        items = self.query(
            sql + " LIMIT :limit OFFSET :offset", limit=limit, offset=offset, **values
        ).all()
        return dict(items=items, limit=limit, offset=offset, total=total)

    def list_students(self, limit, offset):
        return self.page(
            """
        SELECT s.*,g.name AS current_group FROM students s
        LEFT JOIN enrollments e ON e.student_id=s.id AND e.institution_id=s.institution_id
          AND s.status='active' AND e.status='active' AND e.start_date<=current_date
          AND (e.end_date IS NULL OR e.end_date>=current_date)
        LEFT JOIN student_groups g ON g.id=e.group_id AND g.institution_id=s.institution_id
          AND g.status='active'
        WHERE s.institution_id=:tenant ORDER BY s.last_name,s.first_name,s.external_id
        """,
            limit,
            offset,
        )

    def student(self, sid: UUID, lock=False):
        row = self.query(
            "SELECT * FROM students WHERE institution_id=:tenant AND id=:sid"
            + (" FOR UPDATE" if lock else ""),
            sid=sid,
        ).first()
        if not row:
            raise missing()
        return row

    def details(self, sid):
        student = self.student(sid)
        groups = self.query("""SELECT id,name,status FROM student_groups
                             WHERE institution_id=:tenant
                             ORDER BY name""").all()
        rows = self.query(
            """
        SELECT id,institution_id,student_id,group_id,start_date,end_date,status,
               changed_at,history_id::text AS history_id
        FROM (
        SELECT id,institution_id,student_id,group_id,start_date,end_date,status,
               NULL::timestamptz AS changed_at, NULL::bigint AS history_id
        FROM enrollments WHERE institution_id=:tenant AND student_id=:sid
        UNION ALL
        SELECT id,institution_id,student_id,group_id,start_date,end_date,status,
               changed_at,history_id
        FROM enrollment_history WHERE institution_id=:tenant AND student_id=:sid
        ) AS versions
        ORDER BY changed_at DESC NULLS FIRST,versions.history_id DESC,start_date DESC,id
        """,
            sid=sid,
        ).all()
        return dict(student=student, groups=groups, enrollments=rows)

    def write_student(self, sid, values):
        if not sid:
            return self.save(
                """INSERT INTO students
              (institution_id,external_id,first_name,last_name,birth_date,status)
              VALUES (:tenant,:external_id,:first_name,:last_name,:birth_date,:status)
              RETURNING *""",
                **values,
            )
        return self.save(
            """UPDATE students SET external_id=:external_id,first_name=:first_name,
            last_name=:last_name,birth_date=:birth_date,status=:status
            WHERE institution_id=:tenant AND id=:sid
            RETURNING *""",
            sid=sid,
            **values,
        )

    def withdraw(self, sid):
        self.query(
            """UPDATE enrollments SET status='withdrawn',end_date=greatest(start_date,current_date)
          WHERE institution_id=:tenant AND student_id=:sid AND status='active'
          AND (end_date IS NULL OR end_date>=current_date)""",
            sid=sid,
        )

    def deactivate(self, sid):
        self.save(
            """UPDATE students SET status='inactive' WHERE institution_id=:tenant
                     AND id=:sid RETURNING id""",
            sid=sid,
        )

    def check_group(self, gid: UUID):
        if not self.query(
            """SELECT id FROM student_groups WHERE institution_id=:tenant
            AND id=:gid AND status='active' FOR SHARE""",
            gid=gid,
        ).first():
            raise missing()

    def write_enrollment(self, sid, eid, values):
        if not eid:
            return self.save(
                """INSERT INTO enrollments
              (institution_id,student_id,group_id,start_date,end_date)
              VALUES (:tenant,:sid,:group_id,:start_date,:end_date) RETURNING *""",
                sid=sid,
                **values,
            )
        return self.save(
            """UPDATE enrollments SET group_id=:group_id,start_date=:start_date,
            end_date=:end_date WHERE institution_id=:tenant AND student_id=:sid AND id=:eid
            AND status='active' RETURNING *""",
            sid=sid,
            eid=eid,
            **values,
        )

    def close(self, sid, eid, status, end_date):
        return self.save(
            """UPDATE enrollments SET status=:status,
            end_date=coalesce(:finish,greatest(start_date,least(end_date,current_date)))
            WHERE institution_id=:tenant
            AND student_id=:sid AND id=:eid AND status='active' RETURNING *""",
            sid=sid,
            eid=eid,
            status=status,
            finish=end_date,
        )

    def enrollment(self, eid):
        row = self.query(
            "SELECT * FROM enrollments WHERE institution_id=:tenant AND id=:eid", eid=eid
        ).first()
        if not row:
            raise missing()
        return row

    def enrollments(self, sid, gid, at, limit, offset):
        sql = "SELECT * FROM enrollments WHERE institution_id=:tenant"
        if sid:
            sql += " AND student_id=:sid"
        if gid:
            sql += " AND group_id=:gid"
        if at:
            sql += " AND status='active' AND :at BETWEEN start_date AND coalesce(end_date,:at)"
        return self.page(
            sql + " ORDER BY start_date DESC,id", limit, offset, sid=sid, gid=gid, at=at
        )
