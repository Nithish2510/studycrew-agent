# AI agents and tools

An AI agent is a program that uses a model to choose or sequence actions toward a goal. A typical agent loop receives a request, proposes a plan, calls an allowed tool, observes the tool result, and decides what to do next. The application should define which tools exist and validate each tool request before execution.

An agent with a read-only search tool can find relevant notes without changing them. A tool router can reject unknown tool names, malformed arguments, or requests above a configured call limit. Bounded loops make the workflow easier to inspect and test.

An agent plan is a proposal, not proof that the plan is correct. Important results need evaluation, clear evidence, and a human review step.
