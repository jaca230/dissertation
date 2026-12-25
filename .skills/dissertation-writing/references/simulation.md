# Simulation Section

- Frame simulation as both a proof of concept for the analysis and a first implementation of reconstruction methods intended to run on real data.
- State that reconstruction should run after either simulated Monte Carlo events have passed through detector-response models or real data have been converted into common detector-level objects.
- Describe Geant4 as configurable for many detector and event studies; stopped pion production is the primary Phase-I mode, not the only possible configuration.
- Describe geometry construction as flexible and configurable, not as a fixed list of detector components.
- Describe truth outputs as examples, not an exhaustive inventory.
- Describe detector response as adding detector resolution, thresholds, timing, segmentation, inactive material, pileup, and related limitations. Do not say it makes Monte Carlo "imperfect."
- Emphasize Docker/container reproducibility and configurable production workflows more than generic build-system details.
- Describe modular staging as supporting detector R\&D, replacement/removal of stages, and isolated studies.
- For machine learning, describe `pioneerML` as a plugin-based framework that can support multiple appended models.
- Treat PURITY as one model housed in a plugin, not as the only model or the general framework itself.
- When discussing graph inputs, phrase them as an example implementation: a plugin can form graph representations from event data supplied as nodes with optional calorimeter information.
