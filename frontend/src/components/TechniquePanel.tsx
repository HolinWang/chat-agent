import { techniques } from "../techniques/techniques";
import type { ChatDebug } from "../types/chat";

type Props = {
  debug?: ChatDebug;
};

export function TechniquePanel({ debug }: Props) {
  return (
    <section className="technique-panel">
      <h2>七种技术最小落地</h2>
      <div className="technique-list">
        {techniques.map((item) => (
          <article key={item.name} className="technique-item">
            <strong>{item.name}</strong>
            <span>{item.frontend}</span>
            <span>{item.backend}</span>
            {debug?.[item.key] ? (
              <em>{debug[item.key]}</em>
            ) : null}
          </article>
        ))}
      </div>
    </section>
  );
}
