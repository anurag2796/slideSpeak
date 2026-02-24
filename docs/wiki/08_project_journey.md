# Project Journey

Slide Speak was born originally as a lightweight CLI side-project attempting to stitch disjointed text scripts against simple presentation slides using classical ML vector maps (TF-IDF string weighting). 

### The Visual Pivot
As presentations heavily rely on un-copyable graphical elements like diagrams, charts, and image references, standard natural language processing failed to capture meaningful context. The "Hybrid Architecture" was introduced, migrating dependency layers onto heavy-duty Vision LLMs like `LLaVA` and `BakLLaVA`.

However, the hardware constraints of prompting vision transformers continuously on 100+ slide decks highlighted extreme latencies. The compromise mapped out to building the current **Heuristic Branching Pipeline**—determining computationally if a slide actually *needs* vision tech or if text processing suffices.

### The Full-Stack Transition
As usability demands extended past terminal inputs, the project spun up a web expansion integrating a `FastAPI` operational core to proxy long-running Python processes towards a newly implemented React GUI front-end. The codebase now aims to marry simple interfaces with robust offline AI models.
