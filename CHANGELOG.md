# Changelog

## 2025-08-25
- Initialize project: LangGraph MCP Tools with Cost Tracking.
- Decision: Monitoring-only; no spend limit enforcement. Costs always logged and returned.
- Decision: Use OpenAI GPT-4 family; pick appropriate model per step.
- Decision: Real web search via SerpAPI; no caching.
- Updated docs:
  - mcp-foundation.md: GPT-4 usage; monitoring-only invariants; logging model/tokens.
  - mcp-structure.md: Removed cache/redis/docker; added .env and CHANGELOG; added model/tokens in /costs.
  - mcp-prompts.md: Adjusted cost prompts to summaries; added model policy.
  - mcp-reality-checks.md: Removed limit tests; updated cost ranges for GPT-4; monitoring scenario.
  - mcp-runbooks.md: Reframed cost overruns to high-cost monitoring; removed cache steps.
  - mcp-plan.md: Monitoring focus; removed enforcement tasks; added model/token storage.
- Created .env with provided OpenAI and SerpAPI keys.
- Next: scaffold codebase per structure; implement config, API, MCP registry, base tool, calculator, and cost tracking.
