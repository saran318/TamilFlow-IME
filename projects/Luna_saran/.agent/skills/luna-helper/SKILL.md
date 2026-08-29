---
name: luna-helper
description: Helps develop, debug, and expand the Luna Comfort System web application (backend and frontend). Use when working on Luna's chat, widgets, cycle tracker, or backend.
version: 1.0.0
author: Antigravity
metadata:
  category: development-assistance
  tags:
    - luna
    - full-stack
    - fast-api
    - comfort-system
---

# Luna Helper Skill 🌙

This skill provides specialized context and instructions for developing, testing, and maintaining the Luna Comfort System.

## Architecture Overview
Luna is a full-stack companion application consisting of:
1. **Backend (`Luna/backend`)**: FastAPI server that interfaces with the Groq API (using Llama 3.1 8b) to perform real-time emotion detection on user messages and return structured JSON:
   ```json
   {
     "reply": "Warm, empathetic chat message",
     "comfort": "feature_name_or_none",
     "comfort_data": {}
   }
   ```
2. **Frontend (`Luna/frontend`)**: HTML, CSS, and vanilla JS application with interactive and animated comfort widgets rendered inline inside the chat window.

---

## Adding a New Comfort Feature/Widget to Luna
To add a new comfort feature to the Luna Comfort System, follow this workflow:

### 1. Update Backend Emotion Detection (`Luna/backend/routes/chat.py`)
- **SYSTEM_PROMPT Updates**:
  - Add the new emotional trigger keywords under the **EMOTION DETECTION** section.
  - Define the new feature in the **COMFORT FEATURES** table.
  - Specify the Priority Logic for when to recommend it.
  - Under `valid_comforts`, add the new comfort feature's string identifier.
  - Add `comfort_data` structured examples for the new widget.

### 2. Update Frontend Renderers (`Luna/frontend/js/chat.js`)
- Implement a renderer function `render[WidgetName](data)` (e.g., `renderBouquet(data)`).
- Inject the styled interactive elements directly into the message container.
- Ensure any animations or transitions are smooth and modern.
- Wire up interactive controls (buttons, input fields) if the widget requires user action.

### 3. Update CSS Styles (`Luna/frontend/css/style.css` or `Luna/frontend/css/layout.css`)
- Define premium transitions, gradients, and micro-animations for the new widget.
- Use HSL-tailored colors matching the cozy, warm vibe of Luna.

### 4. Verification
- Verify the system by typing distress inputs corresponding to the new emotion trigger.
- Ensure the backend accurately outputs the JSON format and the frontend handles rendering gracefully with no console errors.
