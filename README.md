<div align="center">

![Aadhil Ahamath — engineering banner](./assets/profile-banner.svg)

### AI / ML ENGINEERING · SOFTWARE SYSTEMS · EXPERIMENTAL BUILDING

**B.E. Computer Science & Engineering — Artificial Intelligence & Machine Learning**  
PSG College of Technology · 2025–2029

[![GitHub](https://img.shields.io/badge/GitHub-REPOSITORIES-161B22?style=for-the-badge&logo=github)](https://github.com/aadhilahamath07-pixel)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-CONNECT-0A66C2?style=for-the-badge&logo=linkedin)](https://linkedin.com/in/aadhil-ahamath-5a9aab387/)
[![Email](https://img.shields.io/badge/Email-CONTACT-BB4430?style=for-the-badge&logo=gmail&logoColor=white)](mailto:aadhilahamath07@gmail.com)

</div>

---

## 01 / ENGINEERING PROFILE

I build and investigate software systems across **machine learning, language models, and application engineering**. My focus is understanding the full path from data and model design to evaluation and usable interfaces.

| Area | Current direction |
|---|---|
| Language models | Decoder-only Transformers, tokenization, training and inference |
| Applied ML | Experimental data workflows, prediction and explainability |
| AI systems | Model integration, assistant orchestration, memory and optional voice |
| Software | Python applications, APIs and full-stack foundations |

## 02 / SYSTEMS I'M BUILDING

<table>
<tr>
<td width="50%" valign="top">

### 🧠 PythonMind
**Small Language Model + coding assistant**

Two distinct tracks:
- **Core:** decoder-only Transformer implemented in PyTorch.
- **Pro:** assistant integrated with the pretrained Qwen2.5-Coder-0.5B-Instruct model.

[Repository →](https://github.com/aadhilahamath07-pixel/pythonmind) · [Live app →](https://python34aadhil.streamlit.app/)

</td>
<td width="50%" valign="top">

### 🔬 Al–Cu Welding ML
**Traceable research data → model evaluation**

A literature-informed workflow for assembling experimental laser-welding data, auditing source quality, analysing outcomes and evaluating carefully scoped ML models.

[Repository →](https://github.com/aadhilahamath07-pixel/AlCu-Laser-Welding-ML)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🤖 JARVIS / OpenJarvis
**Modular personal AI assistant**

In active development: model integration, memory services, optional voice infrastructure and a CPU-conscious design.

<sub>Private project · Not presented as production-ready</sub>

</td>
<td width="50%" valign="top">

### ⚙️ Application Engineering

- [Upgraded Calculator](https://github.com/aadhilahamath07-pixel/upgraded-calculator)
- [Legioners Project](https://github.com/aadhilahamath07-pixel/Legioners-Project)

Building practical applications and strengthening software design fundamentals.

</td>
</tr>
</table>

---

## 03 / PYTHONMIND — MODEL ARCHITECTURE

The Core and Pro tracks are intentionally kept separate: one is a from-scratch educational Transformer; the other integrates a pretrained coding model.

```mermaid
flowchart TB
    U["User prompt"] --> F["Prompt formatting"]
    F --> T["Tokenizer"]
    T --> I["Token IDs"]
    I --> E["Token + positional embeddings"]
    E --> A["Causal multi-head self-attention"]
    A --> X["Feed-forward blocks"]
    X --> R["Residual connections + LayerNorm"]
    R --> O["Output projection / logits"]
    O --> D["Autoregressive decoding"]
    D --> V["Generated response"]
    style U fill:#102B4A,stroke:#58A6FF,color:#fff
    style A fill:#123B63,stroke:#00C9A7,color:#fff
    style D fill:#123B63,stroke:#00C9A7,color:#fff
    style V fill:#063B36,stroke:#00C9A7,color:#fff
```

**Application path**

```mermaid
flowchart LR
    UI["Streamlit UI / CLI"] --> API["FastAPI inference API"]
    API --> SEL{"Model selection"}
    SEL --> CORE["PythonMind Core"]
    SEL --> PRO["PythonMind Pro"]
    CORE --> OUT["Generated output"]
    PRO --> OUT
    OUT --> CHECK["Evaluation / review"]
    style SEL fill:#102B4A,stroke:#58A6FF,color:#fff
    style CORE fill:#123B63,stroke:#00C9A7,color:#fff
    style PRO fill:#123B63,stroke:#00C9A7,color:#fff
```

**Engineering distinction:** Core is trained from scratch as an experiment. Pro uses a third-party pretrained model. Their results should not be combined as if they were the same training track.

## 04 / AL–CU WELDING ML — RESEARCH PIPELINE

```mermaid
flowchart TD
    S["Published experimental studies"] --> X["Source inspection & extraction"]
    X --> C["Cleaning + standardisation"]
    C --> M["Source-traceable master dataset"]
    M --> Q["Quality-control audit"]
    Q --> E["Source-aware exploratory analysis"]
    E --> G["Target eligibility & comparability"]
    G --> B["Baseline / candidate ML models"]
    B --> V["Grouped validation + error analysis"]
    V --> R["Interpretation, uncertainty & reporting"]
    style M fill:#123B63,stroke:#00C9A7,color:#fff
    style Q fill:#102B4A,stroke:#58A6FF,color:#fff
    style V fill:#123B63,stroke:#00C9A7,color:#fff
```

The project prioritises data provenance, target suitability and validation boundaries. Early model results are preliminary and are not treated as external validation or proof of physical causation.

## 05 / JARVIS — MODULAR ASSISTANT CONCEPT

A high-level view of the components being developed. Optional capabilities remain optional; voice is not assumed to be always listening.

```mermaid
flowchart TB
    USER["User"] --> UI["Interface / command input"]
    UI --> ORCH["Assistant orchestration"]
    ORCH --> MODEL["Model provider"]
    ORCH <--> MEM["Memory service"]
    ORCH --> TOOLS["Approved tools / actions"]
    ORCH --> RESP["Response handling"]
    VOICE["Optional voice input / output"] -.-> UI
    RESP -.-> VOICE
    style ORCH fill:#123B63,stroke:#00C9A7,color:#fff
    style MODEL fill:#102B4A,stroke:#58A6FF,color:#fff
    style MEM fill:#102B4A,stroke:#58A6FF,color:#fff
    style TOOLS fill:#102B4A,stroke:#58A6FF,color:#fff
```

## 06 / TECHNOLOGY MAP

| Layer | Technologies |
|---|---|
| Languages | Python · C · Java · JavaScript |
| AI / ML | PyTorch · scikit-learn · Transformers |
| Computer vision | MediaPipe |
| Frontend | HTML · CSS · React |
| Backend & data | FastAPI · Node.js · Express · MongoDB |
| Workflow | Git · GitHub · VS Code |

## 07 / CURRENT ENGINEERING FOCUS

- [ ] Improve reproducible evaluation and generalisation in PythonMind.
- [ ] Expand source-aware analysis and validation in Al–Cu welding ML.
- [ ] Continue modular development of JARVIS and its voice infrastructure.
- [ ] Strengthen API design, testing and maintainable application architecture.

---

<div align="center">

### CONNECT

[LinkedIn](https://linkedin.com/in/aadhil-ahamath-5a9aab387/) · [Email](mailto:aadhilahamath07@gmail.com) · [GitHub](https://github.com/aadhilahamath07-pixel)

**Learn deeply. Build deliberately. Validate carefully.**

</div>
