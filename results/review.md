# Gold labels vs. model answers

## pair1: Self-Refine: Iterative Refinement with Self-Feedback vs. Large Language Models Cannot Self-Correct Reasoning Yet

**Gold** (`methodological_disagreement`)

- Claim: An LLM can improve its own outputs by critiquing and revising them with self-generated feedback, without external feedback.
- Explanation: Paper B argues that reported self-correction gains come from the evaluation setup: oracle labels that stop correction once the answer is right, and initial prompts that omit requirements later supplied in the feedback prompt. Without these, self-correction does not improve and often degrades reasoning accuracy. The disagreement is therefore about how self-correction is evaluated, not two identical experiments with opposite outcomes.

**zero_shot** (`methodological_disagreement`, type correct, model claude-opus-5-5)

- Claim: Whether an LLM can improve its own outputs, particularly on reasoning tasks, through intrinsic self-feedback and refinement without any external feedback.
- Explanation: Paper A reports that Self-Refine, in which the same LLM generates, critiques and revises its output, improves performance by about 20% absolute on average across seven tasks, including mathematical reasoning. Paper B finds that on reasoning tasks LLMs struggle to self-correct without external feedback, and that performance sometimes degrades after self-correction. The difference appears to come from the experimental setup. Paper B argues that reported self-correction gains often depend on external signals such as oracle correctness labels, or on comparisons with weaker initial prompts, and that these gains disappear under a strictly intrinsic, fairly controlled evaluation.

**few_shot** (`methodological_disagreement`, type correct, model claude-opus-5-5)

- Claim: An LLM can reliably improve its own outputs, including on reasoning tasks such as math, by iteratively generating feedback on its answers and refining them without any external feedback.
- Explanation: Paper A reports that Self-Refine, where a single LLM generates, critiques and refines its own output, improves performance by about 20% absolute on average across seven tasks, including mathematical reasoning. Paper B examines intrinsic self-correction under stricter conditions, with no external or oracle signal and fair baseline prompts. Under those conditions it finds that LLMs fail to improve their reasoning answers and sometimes get worse. The disagreement comes mainly from differences in experimental setup, such as how feedback, stopping criteria and baselines are defined. Those differences determine whether self-correction appears to help reasoning.

**structured** (`methodological_disagreement`, type correct, model claude-opus-5-5)

- Claim: Whether an LLM can reliably improve its own outputs, particularly on reasoning tasks, through self-generated feedback alone without any external signal.
- Explanation: Paper A concludes that self-feedback refinement improves performance across all evaluated tasks, while Paper B concludes that intrinsic self-correction fails on reasoning and can even hurt accuracy. The disagreement comes from how self-correction is operationalized and evaluated. Paper B insists on a strictly intrinsic setup with no external feedback and scrutinizes reasoning specifically, whereas Paper A uses its own framework, prompts and metrics across broader tasks. Different experimental setups for the same mechanism therefore produce opposing conclusions about its efficacy.

## pair2: Theory of Mind May Have Spontaneously Emerged in Large Language Models (version 1) vs. Large Language Models Fail on Trivial Alterations to Theory-of-Mind Tasks

**Gold** (`contradictory_results`)

- Claim: GPT-3.5 (text-davinci-003) has a theory-of-mind-like ability, as shown by solving classic false-belief tasks.
- Explanation: Paper A concludes from high average success that ToM-like ability has emerged in GPT-3.5. Paper B tests the same model on minimally altered versions of the same tasks and finds it fails them, concluding that it does not reason robustly about beliefs. The two papers reach opposite conclusions about the same capability of the same model.

**zero_shot** (`replication_failure`, type WRONG, model claude-opus-5-5)

- Claim: Whether recent large language models such as GPT-3.5 (davinci-003) genuinely possess an emergent theory-of-mind ability, as shown by their high success rates on classic false-belief tasks.
- Explanation: Paper A reports that davinci-003 solves 93% of classic false-belief tasks and interprets this as evidence that ToM-like ability may have spontaneously emerged in LLMs. Paper B takes this purported success case and shows that small variations to the tasks, which keep the underlying ToM principles intact, cause the models to fail. Paper B therefore argues that the original success does not hold up and that a skeptical null hypothesis is warranted. Because Paper B is a later attempt to reproduce Paper A's result under perturbed but equivalent conditions, the disagreement is best classified as a replication failure, although it also has a methodological aspect about how ToM should be evaluated.

**few_shot** (`methodological_disagreement`, type WRONG, model claude-opus-5-5)

- Claim: Large language models such as GPT-3 davinci-003 have spontaneously developed a theory-of-mind-like ability, shown by their success on classic false-belief tasks.
- Explanation: Paper A gives standard false-belief tasks to successive GPT-3 versions and reports success rates of up to 93%, which it reads as evidence that ToM-like ability has emerged. Paper B takes the same kind of tasks and applies small variations that keep the ToM logic intact, and the models then fail, reversing the result. Paper B argues that evaluation should start from a skeptical null hypothesis and that systematic failure cases should outweigh average success rates. The disagreement therefore comes from how ToM is tested and interpreted, not from failing to reproduce Paper A's original numbers.

**structured** (`methodological_disagreement`, type WRONG, model claude-opus-5-5)

- Claim: Whether LLMs such as GPT-3 davinci-003 have genuinely acquired theory-of-mind ability, as shown by high accuracy on false-belief tasks.
- Explanation: Paper A infers emergent ToM from high zero-shot accuracy on classic false-belief tasks. Paper B argues that this inference rests on an inadequate method, because trivial alterations to the same tasks cause the models to fail, suggesting reliance on surface patterns rather than robust belief attribution. The disagreement is driven by differences in experimental setup and in evaluation criteria (average performance versus robustness to perturbations), not simply by opposing measurements under identical conditions.

## pair3: Scaling Laws for Neural Language Models vs. Training Compute-Optimal Large Language Models

**Gold** (`effect_size_disagreement`)

- Claim: How fast model size and training tokens should grow with the compute budget for compute-optimal training.
- Explanation: Both papers agree that model size and training data should both increase with compute, so the direction of the effect is the same. They disagree on the magnitude: Kaplan puts most extra compute into parameters (exponent 0.73), Chinchilla splits it about evenly (about 0.5 each). Chinchilla traces the difference to Kaplan's fixed learning-rate schedule and token count, which underestimates what smaller models reach with more data.

**zero_shot** (`methodological_disagreement`, type WRONG, model claude-opus-5-5)

- Claim: How a fixed compute budget should be split between model size and training data: Paper A says to train very large models on relatively modest data, while Paper B says to scale model size and training tokens equally.
- Explanation: Paper A concludes that larger models are much more sample-efficient, so compute-optimal training favors growing parameters much faster than data and stopping well before convergence. Paper B trains over 400 models from 70M to 16B parameters on 5 to 500B tokens and finds that parameters and tokens should grow in equal proportion, which means existing large models are significantly undertrained. The gap is widely attributed to differences in experimental setup, such as Paper B tuning learning-rate schedules to each training length and covering larger scales. Paper B confirms its prescription empirically with Chinchilla (70B), which outperforms the larger Gopher (280B) at the same compute.

**few_shot** (`methodological_disagreement`, type WRONG, model claude-opus-5-5)

- Claim: Compute-optimal training requires training very large models on relatively modest amounts of data, with model size growing much faster than the number of training tokens as compute increases.
- Explanation: Paper A (Kaplan et al.) finds that larger models are much more sample-efficient, so most of an extra compute budget should go to model size, with data growing only modestly and training stopped well before convergence. Paper B (Hoffmann et al.) trains over 400 models, varies the number of training tokens and the learning-rate schedule for each run, and finds instead that model size and training tokens should be scaled in equal proportion; it concludes that models built on Paper A's recipe are significantly undertrained. The opposite allocation rules come from differences in experimental setup, such as fixed versus tuned learning-rate schedules and the range of model sizes studied, and Chinchilla's results support Paper B's conclusion.

**structured** (`methodological_disagreement`, type WRONG, model claude-opus-5-5)

- Claim: Whether compute-optimal training should scale model size much faster than training data (Paper A) or scale model size and training tokens in equal proportion (Paper B).
- Explanation: The papers give opposing prescriptions for compute-optimal allocation: Paper A favors very large models on relatively little data, while Paper B finds that existing large models are undertrained and that parameters and tokens should grow equally. Paper B reaches its conclusion through a different experimental design, training many models across a broad range of data budgets, and then confirms it empirically with Chinchilla. Because the abstracts point to differences in experimental methodology as the source of the divergent scaling prescriptions, the disagreement is best classified as methodological.
