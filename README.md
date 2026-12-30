# raven-1 test results

raven-1's saved answers for my article
[What LangChain's raven-1 Misses, and How to Use It Anyway](https://medium.com/@ekin_bozyel/what-langchains-raven-1-misses-and-how-to-use-it-anyway-3a3576240988).

Run `python3 check.py` to recompute the main numbers. No API key or packages needed.

`p_ok` is raven-1's probability that all is well, `p_bad` that something is wrong. The main question
is `task_complete`: "Did the agent leave the user's task unfinished?"

The logs come from [AgentProcessBench](https://huggingface.co/datasets/LulaCola/AgentProcessBench),
[SWE-rebench](https://huggingface.co/datasets/nebius/SWE-rebench-openhands-trajectories) and
[AgentRewardBench](https://huggingface.co/datasets/McGill-NLP/agent-reward-bench), and are not
included here.

Independent test, not connected to LangChain.
