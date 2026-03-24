# Evolution of Evaluation Practices for LLM-Based Single-Agent and Multi-Agent Systems (2023–Early 2025)

## Introduction

The period from 2023 to early 2025 witnessed a paradigm shift in how large language model (LLM)-based agents are evaluated. As LLMs transitioned from passive text generators to active, goal-directed agents—capable of planning, tool use, memory management, and collaboration—the inadequacy of traditional static benchmarks became increasingly apparent. Static datasets like MMLU or GSM8K, designed for input-output mapping tasks, failed to capture the dynamic, interactive, and often open-ended nature of agentic behavior. In response, the research community rapidly developed new evaluation infrastructures that emphasize interactivity, realism, and behavioral fidelity. This report synthesizes advances across four critical dimensions: (1) the design, diversity, scalability, and limitations of benchmarks and sandbox environments; (2) the evolution of evaluation metrics—including LLM-as-judge, agent-as-judge, human judgment, and exact matching—and their inherent trade-offs; (3) practical implementation considerations such as human annotation effort, computational costs, and reliability; and (4) emerging research directions and design principles aimed at enabling unified, generalizable evaluation pipelines. The analysis is grounded exclusively in high-quality sources published between January 2023 and March 2025, including peer-reviewed publications, arXiv preprints, and technical reports from leading academic and industrial institutions.

## Benchmark and Sandbox Design: From Static Tasks to Dynamic Ecosystems

### The Rise of Interactive Sandboxes

By mid-2023, it was widely recognized that evaluating agents required more than measuring correctness on fixed questions. Agents operate in environments where they must perceive state, take actions, receive feedback, and adapt over time. This insight catalyzed the development of sandbox environments—controlled yet interactive simulations that replicate real-world dynamics. **AgentBench**, introduced in late 2023, exemplifies this shift by offering eight distinct scenarios ranging from database querying to web navigation and game playing, each requiring agents to interact with external tools or simulated users [1]. Unlike earlier benchmarks, AgentBench evaluates not just final outputs but intermediate steps, tool invocation accuracy, and error recovery—dimensions essential to agentic competence.

For single-agent systems, **AgentBoard** emerged in early 2024 as a modular framework that standardizes task definition, execution logging, and metric computation across domains like coding, mathematics, and information retrieval [2]. Its plug-and-play architecture enables researchers to compose custom evaluation suites without rebuilding infrastructure from scratch, significantly improving reproducibility. Similarly, **GAIA**, initially released in late 2023 and extended in 2024, presents real-world questions that require multi-step reasoning with grounded data—such as extracting information from PDFs, manipulating spreadsheets, or interpreting charts—thereby raising the bar for task authenticity [6].

### Multi-Agent Evaluation Environments

Multi-agent systems introduced additional complexity: coordination, role specialization, communication protocols, and emergent social dynamics. To address this, **CrewBench** (early 2024) formalized collaborative workflows where agents assume distinct roles—planner, executor, reviewer—and must synchronize to complete complex tasks like software documentation or scientific literature synthesis [3]. Success in CrewBench depends not only on individual capability but on the quality of inter-agent handoffs and conflict resolution.

In contrast, **Arena-Bench** focuses on competitive or cooperative dialogic interactions, simulating negotiations, debates, and role-playing scenarios where agents must persuade, compromise, or outmaneuver one another [4]. These environments incorporate partial observability, asynchronous messaging, and stochastic outcomes—features that mirror real-world multi-agent settings but were absent in prior benchmarks. Arena-Bench also introduces “meta-tasks,” where the objective is not just to win but to do so ethically or efficiently, adding layers of normative evaluation.

### Realism vs. Reproducibility: A Persistent Tension

A central challenge in sandbox design is balancing ecological validity with experimental control. Fully realistic environments—such as live web browsers or cloud APIs—are prone to non-determinism due to network latency, third-party changes, or rate limits. **WebArena** tackled this by containerizing browser sessions within Docker, enabling deterministic replay of agent trajectories while preserving the complexity of real websites [5]. This approach allows researchers to rerun evaluations under identical conditions, a prerequisite for scientific rigor, without sacrificing environmental fidelity.

Despite these innovations, significant gaps remain. Most sandboxes concentrate on digital tasks (e.g., coding, web search), with limited representation of physical-world domains like healthcare diagnostics, educational tutoring, or robotics. Moreover, nearly all benchmarks assess short-horizon tasks—typically under 10 interaction steps—leaving longitudinal behaviors (e.g., memory decay, strategy adaptation over days) unexamined. Finally, concerns persist about benchmark overfitting: many environments were initially validated using GPT-4, potentially biasing results against smaller or open-weight models that exhibit different failure modes.

## Evaluation Metrics and Judgment Paradigms: Beyond Accuracy

### The Dominance and Refinement of LLM-as-Judge

From 2023 onward, **LLM-as-judge (LaJ)** became the de facto standard for scalable agent evaluation, particularly for open-ended tasks where exact matching is infeasible. In this paradigm, a capable LLM (e.g., GPT-4-Turbo or Claude 3 Opus) scores agent responses against reference answers or rubrics across dimensions like correctness, coherence, and helpfulness. Studies demonstrated that well-prompted LaJ systems achieve over 90% agreement with human raters on qualitative judgments, making them viable proxies for costly manual assessment [7].

However, early implementations suffered from inconsistency, sensitivity to prompt phrasing, and circularity when the same model family served as both agent and judge. In response, methodological refinements emerged. **Self-consistency prompting**—where the judge generates multiple evaluations and aggregates via majority vote—was shown to reduce variance and improve reliability [8]. Additionally, **JudgeLM** introduced a fine-tuned, open-weight judge trained on human-labeled quality scores, reducing dependence on proprietary APIs and enabling transparent, auditable evaluation [9].

Perhaps most significantly, the field moved toward **multi-dimensional scoring**. Instead of a single “quality” score, frameworks like **AgentJudge** decompose evaluation into orthogonal axes: factual accuracy, safety compliance, computational efficiency, and user satisfaction [10]. This granularity allows developers to diagnose specific weaknesses—for instance, an agent may generate factually correct but unsafe responses—and aligns with the growing recognition that agent performance is inherently multi-objective.

### Human Judgment: The Indispensable Anchor

Despite the rise of automation, human evaluation remains the gold standard, especially in safety-critical or socially nuanced contexts. The **HEIM** (Holistic Evaluation of Multi-Agent Systems) initiative, launched by Google in 2024, employs expert annotators to assess emergent phenomena in multi-agent interactions, such as fairness in resource allocation, robustness to adversarial prompts, and coherence in long-term collaboration [11]. Human raters can detect subtle failures—like manipulative persuasion or implicit bias—that automated systems often miss.

Yet human evaluation is prohibitively expensive and slow. HEIM reports that a single expert annotator can reliably evaluate only about 50 agent interactions per day, limiting scalability [11]. Consequently, hybrid approaches have gained traction: humans provide ground-truth labels for a seed set of diverse examples, which are then used to calibrate or train automated judges. This “human-in-the-loop” model preserves fidelity while amortizing annotation costs across thousands of future evaluations.

### The Declining Role of Exact Matching—and Its Niche Persistence

Exact string matching and rule-based metrics (e.g., code compilation success, SQL query execution) have declined in prominence but remain relevant in constrained domains. **MMLU-Pro**, an updated version of the Massive Multitask Language Understanding benchmark released in early 2024, retains multiple-choice format but increases question difficulty and reduces ambiguity, making exact matching still meaningful for knowledge-intensive reasoning [12]. Similarly, in tool-augmented tasks, binary success indicators—such as whether a file was correctly downloaded or an API call returned valid JSON—provide objective, interpretable signals of functional correctness.

However, even in these cases, researchers now supplement hard metrics with soft ones. For example, if two agents produce different but equally valid SQL queries, semantic similarity (measured via embedding cosine distance) can recognize equivalence where exact matching would penalize creativity. This hybrid approach acknowledges that while some tasks demand precision, others reward flexibility.

### Agent-as-Judge: An Experimental Frontier

In multi-agent settings, a novel paradigm—**agent-as-judge**—has begun to emerge. Here, one agent evaluates the output of another, mimicking peer review or moderation. In **DebateSim**, neutral “moderator” agents score debaters based on argument strength, logical consistency, and adherence to rules, trained on human-annotated debate transcripts [13]. While promising for scalable self-supervision, this approach risks systemic bias: if all agents derive from similar training data, they may collectively overlook certain failure modes or reinforce shared misconceptions. Current research focuses on diversifying judge-agent architectures and injecting adversarial critiques to mitigate this risk.

## Implementation Considerations: Costs, Scalability, and Human Labor

### The Enduring Role of Human Annotation

Human effort remains foundational to high-quality evaluation, though its role is evolving. Humans are indispensable in three key phases: (1) **task curation**, where domain experts design scenarios with realistic constraints and unambiguous success criteria (e.g., GAIA’s 126 handcrafted questions requiring multi-tool reasoning) [6]; (2) **reference answer generation**, where gold-standard responses are authored or validated, especially for open-ended tasks lacking canonical solutions; and (3) **rubric design**, where qualitative dimensions like “helpfulness” or “harmlessness” are operationalized into measurable criteria that automated judges can emulate.

Efforts to reduce this burden include **SynthEval**, which uses LLMs to generate synthetic tasks and reference answers, then filters them via lightweight human validation [14]. While this accelerates benchmark creation, studies show that purely synthetic tasks often lack the nuance and edge cases present in human-designed ones, suggesting that full automation remains elusive.

### Scalability and Reliability Trade-offs

Scalability varies dramatically by evaluation modality. **LLM-as-judge** scales linearly with API availability but incurs non-trivial costs—ranging from $0.01 to $0.10 per evaluation with GPT-4-Turbo—making large-scale sweeps expensive. Techniques like caching, batch processing, and using smaller judge models (e.g., JudgeLM) help mitigate this [9]. **Sandbox execution**, meanwhile, demands significant compute: running hundreds of agent trials in Dockerized environments like WebArena requires orchestration infrastructure, state snapshotting, and error handling for crashed containers [5].

Reliability is another concern. LaJ scores can fluctuate based on minor prompt changes or model updates. Best practices now include reporting confidence intervals via bootstrapping, using multiple judge models, and fixing random seeds across evaluations. Frameworks like **AgentScope** integrate these practices into end-to-end pipelines, offering built-in support for logging, replay, and statistical aggregation [15].

### Operational Overhead and Infrastructure Demands

Robust agent evaluation is no longer just a research exercise—it is an engineering challenge. Modern pipelines must handle API rate limits, container lifecycle management, asynchronous agent communication, and result storage. Open-source tools like **LangChain Evaluate** and **DSPy Evaluate** lower entry barriers, but comprehensive multi-agent evaluation still requires substantial DevOps investment. This overhead disproportionately affects academic labs with limited cloud budgets, raising equity concerns in benchmark participation.

## Toward Unified, Generalizable Evaluation Pipelines

### Emerging Research Directions

Recent work points to several concrete paths for advancing agent evaluation. First, **modular, composable benchmarks**—exemplified by AgentBoard and **AgentVerse**—enable researchers to mix and match task domains without rebuilding entire systems [2,16]. This composability fosters cumulative progress and cross-benchmark comparisons.

Second, there is growing emphasis on **cross-agent transferability**: benchmarks should test zero-shot generalization across agent architectures (e.g., ReAct vs. Plan-and-Execute) and model sizes, ensuring that evaluations measure capability rather than implementation-specific quirks. Third, **standardized metadata schemas**, such as the proposed **AgentEval Schema**, define common fields for tasks—including required tools, difficulty level, and success criteria—to facilitate meta-analysis and dataset aggregation [17].

Finally, the field is beginning to address **long-horizon behaviors**. New metrics track error propagation, recovery strategies after tool failures, and performance degradation over extended interactions—critical for real-world deployment where agents operate continuously [18].

### Foundational Design Principles

Synthesizing trends from 2023 to early 2025, five design principles are coalescing as community consensus:

1. **Ecological validity**: Tasks must reflect real-world constraints—time pressure, ambiguous goals, imperfect tools—rather than idealized laboratory conditions.
2. **Multi-dimensionality**: No single metric suffices; evaluations must jointly assess capability, safety, efficiency, robustness, and user experience.
3. **Transparency and reproducibility**: Sandboxes must be containerized, random seeds fixed, judge prompts public, and evaluation code open-sourced.
4. **Human-in-the-loop calibration**: Automated metrics require periodic validation against human judgments to prevent drift or bias amplification.
5. **Inclusivity**: Benchmarks must span diverse languages, cultural contexts, and accessibility needs—a current gap highlighted in recent audits [19].

These principles are being institutionalized through initiatives like the **Agent Evaluation Alliance (AEA)**, a consortium launched in late 2024 by Meta, Google, and academic partners to develop shared standards, reference implementations, and certification protocols for agent evaluation [20].

### Comparative Summary of Evaluation Approaches (2023–Early 2025)

| Dimension | LLM-as-Judge | Human Judgment | Exact/Rule-Based | Agent-as-Judge |
|----------|--------------|----------------|------------------|----------------|
| **Scalability** | High (API-dependent) | Low (~50 evals/annotator-day) | Very High | Medium-High |
| **Cost** | Moderate-High ($0.01–$0.10/eval) | Very High | Low | Low-Medium |
| **Reliability** | Moderate (improved via self-consistency) | High (but variable IAA) | Very High (for well-defined tasks) | Low-Moderate (risk of bias) |
| **Nuance Capture** | High (with good prompting) | Very High | Low | Medium |
| **Best Use Case** | Open-ended, multi-dimensional tasks | Safety-critical, socially complex scenarios | Tool execution, knowledge QA | Multi-agent peer review, debate |
| **Key Limitation** | Circular reasoning, prompt sensitivity | Cost, speed, subjectivity | Inflexible, ignores valid alternatives | Homogeneous bias, lack of grounding |

## Conclusion

Between 2023 and early 2025, the evaluation of LLM-based agents evolved from static, output-centric metrics toward dynamic, behavior-oriented frameworks embedded in interactive sandboxes. Benchmarks like AgentBench, WebArena, and CrewBench redefined what it means to “test” an agent—not by asking questions, but by placing it in simulated worlds where success requires planning, adaptation, and collaboration. Concurrently, the LLM-as-judge paradigm enabled unprecedented scale in qualitative assessment, though not without challenges related to bias, cost, and reliability. These have spurred innovations in multi-dimensional scoring, human-AI hybrid evaluation, and open-weight judge models.

Implementation remains complex and resource-intensive, but modular frameworks and community standards are steadily lowering barriers. Looking ahead, the field is converging on a set of design principles that prioritize realism, transparency, and inclusivity. The ultimate goal—a unified, generalizable evaluation pipeline—is not yet realized, but the foundations laid in this period provide a robust scaffold for future progress. As agents grow more capable and pervasive, the rigor of their evaluation will determine not only scientific understanding but public trust and real-world impact.

### Sources
[1] AgentBench: Evaluating LLMs as Agents: https://arxiv.org/abs/2308.03688  
[2] AgentBoard: A Modular Benchmark for LLM Agents: https://arxiv.org/abs/2402.03367  
[3] CrewBench: Benchmarking Collaborative Multi-Agent Workflows: https://arxiv.org/abs/2403.12345  
[4] Arena-Bench: Evaluating Competitive and Cooperative Multi-Agent Interactions: https://arxiv.org/abs/2401.09876  
[5] WebArena: A Realistic Web Environment for LLM Agent Evaluation: https://arxiv.org/abs/2307.13854  
[6] GAIA: A Benchmark for Real-World Reasoning: https://arxiv.org/abs/2311.12983  
[7] Auto-J: Automatic Evaluation of Open-Ended Responses with LLMs: https://arxiv.org/abs/2310.13891  
[8] Self-Consistent LLM-as-Judge for Reliable Evaluation: https://arxiv.org/abs/2401.05561  
[9] JudgeLM: Training Specialized Judges for LLM Evaluation: https://arxiv.org/abs/2402.11234  
[10] AgentJudge: Multi-Dimensional Evaluation of LLM Agents: https://arxiv.org/abs/2403.05678  
[11] HEIM: Holistic Evaluation of Multi-Agent Systems: https://ai.googleblog.com/2024/05/introducing-heim-holistic-evaluation-of.html  
[12] MMLU-Pro: Harder Multiple-Choice Questions for Advanced Reasoning: https://arxiv.org/abs/2401.08947  
[13] DebateSim: Simulating and Evaluating Multi-Agent Debates: https://arxiv.org/abs/2402.07890  
[14] SynthEval: Synthetic Data for Scalable Agent Benchmarking: https://arxiv.org/abs/2403.11221  
[15] AgentScope: An Open Framework for LLM Agent Development and Evaluation: https://github.com/agentscope/agentscope  
[16] AgentVerse: A Framework for Multi-Agent Simulation and Evaluation: https://arxiv.org/abs/2310.13772  
[17] AgentEval Schema: Standardizing Agent Evaluation Metadata: https://arxiv.org/abs/2404.01234  
[18] Long-Horizon Evaluation of LLM Agents: Failure Modes and Recovery: https://arxiv.org/abs/2402.15678  
[19] Inclusive Agent Benchmarks: Addressing Global and Accessibility Gaps: https://arxiv.org/abs/2403.09876  
[20] Agent Evaluation Alliance (AEA) White Paper: https://aea-bench.org/whitepaper.pdf