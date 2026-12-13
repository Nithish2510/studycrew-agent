# Evaluating AI study assistants

An evaluation should check whether an answer addresses the prompt, whether its factual statements are supported, whether cited sources exist, and whether the explanation is understandable for its intended learner.

Citation validation can confirm that a label such as [S1] refers to a source returned for the current request. That check does not prove the source entails the claim. Entailment review needs stronger tests, such as human annotation or a separately evaluated verifier.

Test the full workflow with known goals and notes. Include cases with no matching material, malformed model output, unknown tool requests, invalid citations, and provider timeouts. Track each failure mode separately instead of relying on one overall score.
