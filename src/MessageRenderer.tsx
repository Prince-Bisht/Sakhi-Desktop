
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";

import "katex/dist/katex.min.css";
import "./MessageRenderer.css";

interface MessageRendererProps {
  content: string;
}

function normalizeMath(content: string): string {
  // Preserve fenced code blocks and inline code.
  const parts = content.split(
    /(```[\s\S]*?```|`[^`\n]*`)/g
  );

  return parts.map((part, index) => {
    if (index % 2 === 1) {
      return part;
    }

    return part
      .replace(/\\\[([\s\S]*?)\\\]/g, (_, math) =>
        "\n$$\n" + math + "\n$$\n"
      )
      .replace(/\\\(([\s\S]*?)\\\)/g, (_, math) =>
        "$" + math + "$"
      );
  }).join("");
}

export default function MessageRenderer({
  content
}: MessageRendererProps) {
  return (
    <div className="markdown-content">
      <ReactMarkdown
        remarkPlugins={[
          remarkGfm,
          remarkMath
        ]}
        rehypePlugins={[
          rehypeKatex
        ]}
        skipHtml
      >
        {normalizeMath(content)}
      </ReactMarkdown>
    </div>
  );
}
