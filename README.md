# First Agent

![Status](https://img.shields.io/badge/status-in%20development-orange)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Languages](https://img.shields.io/badge/language-English%20%7C%20Spanish-green)
![Mode](https://img.shields.io/badge/runtime-local-lightgrey)

Generic enterprise chatbot implemented as a local Python application.

Chatbot empresarial generico implementado como una aplicacion local en Python.

## Project Status | Estado Del Proyecto

> This project is currently in development.
> Features, commands, prompts, and documentation may continue to change.
>
> Este proyecto se encuentra actualmente en fase de desarrollo.
> Las funciones, los comandos, los prompts y la documentacion pueden seguir cambiando.

## Overview | Resumen

**EN**

First Agent is a lightweight local chatbot designed for internal demos,
testing, and controlled enterprise-style workflows. It does not depend on cloud
services to answer messages and focuses on a clear set of local capabilities.

The assistant can understand English and Spanish. It detects the conversation
language from the first clear message and keeps replying in that language until
the session is reset.

**ES**

First Agent es un chatbot local y ligero pensado para demos internas,
validaciones y flujos sencillos de estilo empresarial. No depende de servicios
en la nube para responder y se centra en un conjunto claro de capacidades
locales.

El asistente puede entender ingles y espanol. Detecta el idioma de la
conversacion a partir del primer mensaje claro y mantiene ese idioma hasta que
la sesion se reinicia.

## Key Functions | Funciones Principales

| Function | Descripcion |
|---|---|
| Session language lock | Detects English or Spanish at conversation start and keeps the response language stable during the session. |
| Dynamic user naming | Lets the user define their name during the conversation. |
| Prompt inspection | Shows the active system prompt used by the chatbot. |
| Safe calculator | Evaluates simple math expressions safely. |
| Session notes | Saves, lists, and removes temporary notes in memory. |
| Recent history | Displays recent conversation messages. |
| Session status | Shows current chatbot state, language, and note count. |
| Full reset | Clears notes, history, and language lock. |

## Technical Specifications | Especificaciones Tecnicas

| Item | Value |
|---|---|
| Application type | Local console chatbot |
| Main language | Python |
| Execution model | Local runtime |
| External dependency for answers | None |
| Persistence | In-memory session state |
| Optional config file | `.env` |
| Supported conversation languages | English and Spanish |
| Prompt customization | `agent/prompts.py` |
| Entry point | `main.py` |

## Project Structure | Estructura Del Proyecto

| Path | Purpose |
|---|---|
| `main.py` | Main application entrypoint |
| `agent/agent.py` | Core chatbot logic and command handling |
| `agent/prompts.py` | System prompt and placeholders |
| `agent/memory.py` | Session memory and history |
| `config/settings.py` | Environment loading and settings |
| `scripts/setup_env.py` | Virtual environment bootstrap |
| `scripts/run_agent.py` | Interactive console runner |
| `tests/test_agent.py` | Automated tests |

## Quick Start | Inicio Rapido

### 1. Set up the environment | Preparar el entorno

```powershell
python scripts/setup_env.py
```

### 2. Run the chatbot | Ejecutar el chatbot

```powershell
.\venv\Scripts\python.exe main.py
```

### 3. Run the tests | Ejecutar las pruebas

```powershell
.\venv\Scripts\python.exe -m pytest -q
```

## Configuration | Configuracion

You can optionally create `.env` from `.env.example`.

Puedes crear opcionalmente un archivo `.env` a partir de `.env.example`.

```env
AGENT_USER_NAME=Tester
```

`AGENT_USER_NAME` defines the initial display name used before the user changes
it inside the conversation.

`AGENT_USER_NAME` define el nombre inicial que usa el chatbot antes de que el
usuario lo cambie dentro de la conversacion.

## Commands | Comandos

| English | Espanol | Purpose |
|---|---|---|
| `help` | `ayuda` | Show available commands |
| `time` | `hora` | Show local time |
| `date` | `fecha` | Show local date |
| `calc 2 + 2` | `calcular 2 + 2` | Evaluate math safely |
| `remember buy milk` | `recuerda comprar leche` | Save a note |
| `forget 1` | `olvida 1` | Remove a saved note |
| `memory` | `memoria` | Show saved notes |
| `insert your name` | `inserta tu nombre` | Update user name |
| `status` | `estado` | Show chatbot session status |
| `prompt` | `mostrar prompt` | Show active system prompt |
| `history` | `historial` | Show recent conversation |
| `reset` | `reiniciar` | Clear session state |
| `exit` | `exit` | Close the app |

Name input:

- EN: `insert your name`
- ES: `inserta tu nombre`

## Prompt Instructions | Instrucciones Del Prompt

Edit `agent/prompts.py` to customize the system prompt.

Edita `agent/prompts.py` para personalizar el prompt del sistema.

Available placeholders:

- `{assistant_name}`
- `{app_name}`
- `{user_name}`
- `{tester_name}`
- `{supported_commands}`
- `{conversation_language}`
- `{language_name}`

Unknown placeholders are preserved as plain text so prompt edits do not crash
the chatbot.

Los placeholders desconocidos se conservan como texto plano para evitar que
una edicion del prompt rompa el chatbot.

## Expected Behavior | Comportamiento Esperado

- The chatbot chooses English or Spanish from the first clear user message
- The selected session language stays active until `reset` or `reiniciar`
- Notes exist only during the current session
- `status` or `estado` shows language, note count, and session summary
- `prompt` or `mostrar prompt` shows the rendered prompt in use

## Manual Test Flow | Flujo Manual De Prueba

```text
hola
ayuda
inserta tu nombre
recuerda comprar leche
memoria
estado
historial
reiniciar
hello
help
insert your name
remember buy milk
status
```

## Quality Checks | Comprobaciones De Calidad

```powershell
.\venv\Scripts\python.exe -m pytest -q
.\venv\Scripts\python.exe -m flake8
.\venv\Scripts\python.exe -m black --check .
```

## Development Notes | Notas De Desarrollo

- The project is intentionally small and local-first
- The command set is controlled and designed for predictable testing
- Documentation should evolve together with the codebase
- More refinements may be added while the project is still in development
