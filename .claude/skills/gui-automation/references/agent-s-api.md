# Agent S API Reference

## Installation
```bash
pip install gui-agents
```

## Basic Usage
```python
from gui_agents import AgentS

agent = AgentS(
    provider="anthropic",
    model="claude-sonnet-4-6",
    ground_provider="vllm",  # or "openai"
    ground_url="http://localhost:8080",
    ground_model="ui-tars-1.5-7b"
)

# Execute task
result = agent.run("Open Chrome and search for weather")
```

## Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `provider` | LLM provider (anthropic, openai) | Required |
| `model` | Model name | Required |
| `ground_provider` | Grounding model provider | Required |
| `ground_url` | Grounding model API URL | Required |
| `grounding_width` | Screen width for grounding | 1920 |
| `grounding_height` | Screen height for grounding | 1080 |

## Grounding Models

### UI-TARS (Recommended)
```bash
# Start with vLLM
vllm serve ByteDance-Seed/UI-TARS-1.5-7B --port 8080
```

### Alternatives
- OmniParser (slower but no GPU needed)
- SeeClick (older, less accurate)

## Error Handling
```python
try:
    result = agent.run(task)
except AgentTimeoutError:
    # Task took too long
except GroundingError:
    # Could not locate UI element
except ActionError:
    # Click/type action failed
```

## Cloud Option
Simular Cloud: https://cloud.simular.ai
- Free tier available
- No local GPU needed
