# `smart-framework`

![Status: Untested](https://img.shields.io/badge/status-untested-yellow)

Transforms rough program ideas, quarterly initiatives, or 5 Whys countermeasures into structured, measurable SMART objectives (**S**pecific, **M**easurable, **A**chievable, **R**elevant, **T**ime-bound) complete with Baseline, Desired Outcome, and Success Measurement KPIs.

## Quickstart

Validate a drafted SMART goal:

```bash
python3 scripts/validate_smart.py examples/reduce-design-review-delays.md
```

Generate a quarterly SMART planning CSV and Markdown tracker:

```bash
python3 scripts/generate_smart_plan.py create --program "DesignOps Q1" --quarter "Q1 2027"
```

Save a platform-native follow-up summary (`confluence`, `slack`, or `email`):

```bash
python3 scripts/generate_smart_plan.py save-summary --program "DesignOps Q1" --channel slack < summary.txt
```
