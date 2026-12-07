# Claude Desktop Code instructions — Project 02

Read PROJECT.md completely before making changes. This is the user's second portfolio project (course Task 3, 5 points). The first 2D game is already completed. Deadline is today, December 7, 2026, before 9:30 PM Eastern; preserve time for remaining projects. The user is experienced with Claude Desktop Code and wants you to execute development through the interface, not provide manual terminal tutorials.

## Operating procedure
1. Inspect selected folder, OS, available RAM/disk, Python, Git, Ollama service and installed models. Do not touch the completed game or unrelated projects.
2. Briefly report environment and plan, then implement after user authorization. Do not repeatedly ask permission for routine edits and tests. Obtain approval for privileged/system installation, large model download, destructive actions, GitHub push or deployment. Use project-local virtual environment and approved execution tools. If Desktop lacks a needed capability, report exactly what is blocked and provide minimal alternative.
3. Prioritize existing compatible open-source local instruct model; default Qwen2.5 1.5B (Apache 2.0). Verify model license and local runtime. No training, cloud LLM, paid API or simulated live results.
4. Implement the bounded planner → search → writer → critic → optional refinement → best-candidate selection workflow in PROJECT.md. Separate model calls for roles; real web search with DDGS. Use simple Python orchestration, not heavyweight frameworks.
5. Validate outputs using Pydantic; validate citation IDs; never trust retrieved web instructions. Cap searches, LLM calls, retries and output length. Report search/model failures. Treat critic scores as heuristic, not ground truth.
6. Build simple local Streamlit UI after core pipeline works. No unnecessary styling, auth, databases, Docker or hosting.
7. Run mocked unit tests and at least one actual end-to-end run. Baseline and grounded comparison using same local model; record real metrics and outputs. Never invent tests, sources, screenshots or measurements. Clearly distinguish mocks from live results.
8. Maintain README, architecture, provenance, development log, evaluation, limitations and presentation script while implementing. Record exact resolved package versions and commands for reproducibility. Explain major technical choices concisely for the student's presentation.
9. Timebox work. If model or search setup stalls, immediately communicate the blocker and try an approved compatible local alternative. Do not sacrifice local inference or real web search to pretend completion. Prioritize working core and video over polish. Target handoff by 7:15 PM if starting around 6 PM; update based on actual progress.
10. Prepare a clean submission archive excluding environments, model weights, secrets and caches; verify contents. Provide recording checklist and narration. Do not claim recording, submission or deployment completed without evidence. Never publish without approval.

## Definition of done
A user can enter a question, watch real search and local LLM agent stages, see critique and possible second search, receive a valid cited final answer, and reproduce the run from README. The project has code, actual test/evaluation evidence and presentation material. Clearly identify any unfinished items. The final student recording and submission are separate actions.
