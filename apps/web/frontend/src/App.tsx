import { useEffect } from "react";

import { sessionState, useChatSession } from "@chainlit/react-client";
import { Playground } from "./components/playground";
import { useRecoilValue } from "recoil";

const userEnv = {};
const CHAINLIT_AUTH_URL =
  import.meta.env.VITE_CHAINLIT_AUTH_URL ?? "http://localhost:8000/custom-auth";

function App() {
  const { connect } = useChatSession();
  const session = useRecoilValue(sessionState);
  useEffect(() => {
    if (session?.socket.connected) {
      return;
    }
    fetch(CHAINLIT_AUTH_URL, { credentials: "include" })
      .then(() => {
        connect({
          userEnv
        });
      });
  }, [connect]);

  return (
    <>
      <div>
        <Playground />
      </div>
    </>
  );
}

export default App;
