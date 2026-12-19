# E-Commerce Price & Stock Monitor

[![CI](https://github.com/mrhusiling/ecommerce-price-stock-monitor/actions/workflows/ci.yml/badge.svg)](https://github.com/mrhusiling/ecommerce-price-stock-monitor/actions/workflows/ci.yml)

**Author:** Raymond Hu ([github.com/mrhusiling](https://github.com/mrhusiling)) | **Portfolio:** [mrhusiling.github.io](https://mrhusiling.github.io)

Automated Python monitor comparing public e-commerce product snapshots to detect **price drops, price hikes, restocks, and stockouts**, outputting a multi-sheet styled Excel diff workbook (`.xlsx`) plus a Slack/Discord-ready JSON webhook alert payload.

> Note: Sample brand/vendor labels are masked with `**` for NDA-grade privacy demonstration.

## Quick Start

```bash
pip install -r requirements.txt
python monitor.py
python -m unittest discover -s tests -v
```
