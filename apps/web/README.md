---
title: "Custom frontend with Chainlit!"
tags: ["custom", "frontend", "chainlit"]
---

# Custom frontend with Chainlit!

The Chainlit websocket client is available in the [@chainlit/react-client](https://www.npmjs.com/package/@chainlit/react-client) npm package.

https://github.com/Chainlit/cookbook/assets/13104895/5cc20490-2150-44da-b016-7e0e2e12dd52

## Install Chainlit and OpenAI

```shell
cd ./backend
pip install -r requirements.txt
```

## Start the Chainlit server

Create a `./chainlit-backend/.env` file:

```.env
OPENAI_API_KEY=YOUR_KEY
```

Start the server in headless mode:

```shell
cd ./backend
uvicorn app:app --host 0.0.0.0 --port 8000
```

## Start the React app

```shell
cd ./frontend
npm i
npm run dev
```

## Start with Docker Compose

```shell
OPENAI_API_KEY=YOUR_KEY docker compose up --build
```

The frontend is published at http://localhost:5173 and the backend is published at http://localhost:8000 by default.
