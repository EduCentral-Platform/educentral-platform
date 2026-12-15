# Graph Report - educentral-platform  (2026-12-14)

## Corpus Check
- 31 files · ~5,134 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 11, .example 1, .ini 1)

## Summary
- 275 nodes · 324 edges · 20 communities (11 shown, 9 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `77fe06d9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- package.json
- api
- dependencies
- backend
- EduCentral · Plataforma
- health.py
- compilerOptions
- with
- test_health.py
- scripts
- pull_request_template.md
- .prettierrc.json
- config.py
- Backend de EduCentral
- Frontend de EduCentral
- educentral-api
- AGENTS.md

## God Nodes (most connected - your core abstractions)
1. `compilerOptions` - 16 edges
2. `EduCentral · Plataforma` - 14 edges
3. `scripts` - 9 edges
4. `with` - 8 edges
5. `Contribuir a EduCentral` - 8 edges
6. `api` - 7 edges
7. `backend` - 6 edges
8. `frontend` - 6 edges
9. `steps` - 5 edges
10. `steps` - 5 edges

## Surprising Connections (you probably didn't know these)
- `health()` --calls--> `check_database()`  [EXTRACTED]
  backend/src/educentral/api/routes/health.py → backend/src/educentral/database.py
- `App()` --calls--> `formatPercent()`  [EXTRACTED]
  frontend/src/App.tsx → frontend/src/lib/format.ts

## Import Cycles
- None detected.

## Communities (20 total, 9 thin omitted)

### Community 0 - "package.json"
Cohesion: 0.07
Nodes (39): devDependencies, eslint@^10.17.0, eslint-config-prettier@^10.2.0, @eslint/js@^10.0.1, eslint-plugin-react-hooks@^7.1.1, eslint-plugin-react-refresh@^0.5.8, globals@^17.15.0, prettier@^3.10.3 (+31 more)

### Community 1 - "api"
Cohesion: 0.07
Nodes (33): build, command, depends_on, environment, healthcheck, ports, condition, environment (+25 more)

### Community 2 - "dependencies"
Cohesion: 0.09
Nodes (24): dependencies, @hookform/resolvers@^7.0.16, react@^19.3.1, react-dom@^19.3.1, react-hook-form@^7.93.0, recharts@^3.11.3, @tanstack/react-query@^5.108.7, zod@^4.6.7 (+16 more)

### Community 3 - "backend"
Cohesion: 0.07
Nodes (28): defaults, name, runs-on, timeout-minutes, name, runs-on, timeout-minutes, concurrency (+20 more)

### Community 4 - "EduCentral · Plataforma"
Cohesion: 0.07
Nodes (26): 1. Definition of Ready (DoR), 2. Definition of Done (DoD), 3. Ramas y commits, 4. Pull requests, 5. Calidad y formato, 6. Seguridad y datos, 7. Referencias, Contribuir a EduCentral (+18 more)

### Community 5 - "health.py"
Cohesion: 0.11
Nodes (4): health(), HealthResponse, check_database(), create_app()

### Community 6 - "compilerOptions"
Cohesion: 0.11
Nodes (17): compilerOptions, allowSyntheticDefaultImports, esModuleInterop, forceConsistentCasingInFileNames, jsx, lib, module, moduleResolution (+9 more)

### Community 7 - "with"
Cohesion: 0.20
Nodes (14): steps, steps, steps, if, name, run, uses, with (+6 more)

### Community 9 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, dev, format, format:check, lint, preview, test (+1 more)

### Community 10 - "pull_request_template.md"
Cohesion: 0.22
Nodes (8): Base de datos, Cambios, Checklist DoD, Evidencia, Historia, Objetivo, Pruebas, Seguridad

### Community 11 - ".prettierrc.json"
Cohesion: 0.29
Nodes (6): endOfLine, printWidth, semi, singleQuote, tabWidth, trailingComma

## Knowledge Gaps
- **1 isolated node(s):** `educentral-api`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 146 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `devDependencies` connect `package.json` to `dependencies`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **What connects `educentral-api` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `package.json` be split into smaller, more focused modules?**
  _Cohesion score 0.0743321718931475 - nodes in this community are weakly interconnected._
- **Why does `scripts` connect `scripts` to `package.json`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Should `api` be split into smaller, more focused modules?**
  _Cohesion score 0.07308377896613191 - nodes in this community are weakly interconnected._
- **Why does `@tanstack/react-query` connect `dependencies` to `package.json`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Should `dependencies` be split into smaller, more focused modules?**
  _Cohesion score 0.08505747126436781 - nodes in this community are weakly interconnected._