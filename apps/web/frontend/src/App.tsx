import { useEffect } from "react";

import { useChatSession } from "@chainlit/react-client";
import { Playground } from "./components/playground";

const CHAINLIT_AUTH_URL =
  import.meta.env.VITE_CHAINLIT_AUTH_URL ?? "http://localhost:8000/custom-auth";

function App() {
  const { connect } = useChatSession();

  useEffect(() => {
    fetch(CHAINLIT_AUTH_URL, { credentials: "include" }).then(() => {
      connect({ userEnv: {} });
    });
  }, [connect]);

  return <Playground />;
}

export default App;
