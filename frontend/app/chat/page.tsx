"use client";

import { FormEvent, useState } from "react";
import { Bot, Send, UserRound } from "lucide-react";
import { AppShell } from "@/components/shell";
import { PageHeader } from "@/components/page-header";
import { api } from "@/lib/api";
import type { ChatResponse } from "@/lib/types";
import { useRequireAuth } from "@/hooks/use-require-auth";

type ChatMessage = {
  role: "user" | "assistant";
  content: string;
  citations?: ChatResponse["citations"];
};

export default function ChatPage() {
  useRequireAuth();
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const message = input.trim();
    if (!message) {
      return;
    }
    setInput("");
    setError(null);
    setLoading(true);
    setMessages((current) => [...current, { role: "user", content: message }]);
    try {
      const response = await api.chat({ message, conversation_id: conversationId });
      setConversationId(response.conversation_id);
      setMessages((current) => [
        ...current,
        { role: "assistant", content: response.message, citations: response.citations }
      ]);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Chat request failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell>
      <PageHeader title="Document chat" description="Ask questions over processed documents and inspect source citations." />
      {error ? <p className="mb-4 rounded border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p> : null}
      <section className="grid min-h-[calc(100vh-180px)] grid-rows-[1fr_auto] rounded border border-line bg-white">
        <div className="space-y-4 overflow-y-auto p-4">
          {messages.length === 0 ? (
            <div className="flex h-full items-center justify-center text-center text-sm text-slate-500">
              Ask about invoices, contracts, validation failures, or any phrase inside uploaded documents.
            </div>
          ) : (
            messages.map((message, index) => (
              <div className="flex gap-3" key={`${message.role}-${index}`}>
                <div
                  className={`mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded ${
                    message.role === "assistant" ? "bg-teal-50 text-brand" : "bg-blue-50 text-accent"
                  }`}
                >
                  {message.role === "assistant" ? <Bot size={17} aria-hidden /> : <UserRound size={17} aria-hidden />}
                </div>
                <div className="min-w-0 flex-1">
                  <div className="whitespace-pre-wrap text-sm leading-6 text-slate-800">{message.content}</div>
                  {message.citations?.length ? (
                    <div className="mt-3 space-y-2">
                      {message.citations.map((citation) => (
                        <div className="rounded border border-line bg-panel px-3 py-2 text-xs text-slate-600" key={citation.document_id + citation.snippet}>
                          <div className="font-medium text-slate-700">Source: {citation.document_id}</div>
                          <div className="mt-1 line-clamp-3">{citation.snippet}</div>
                        </div>
                      ))}
                    </div>
                  ) : null}
                </div>
              </div>
            ))
          )}
        </div>
        <form className="flex gap-3 border-t border-line p-4" onSubmit={submit}>
          <input
            className="focus-ring min-w-0 flex-1 rounded border border-line px-3 py-2 text-sm"
            disabled={loading}
            onChange={(event) => setInput(event.target.value)}
            placeholder="Ask a document question"
            value={input}
          />
          <button
            className="focus-ring inline-flex items-center gap-2 rounded bg-brand px-4 py-2 text-sm font-medium text-white disabled:opacity-60"
            disabled={loading}
            type="submit"
          >
            <Send size={16} aria-hidden />
            Send
          </button>
        </form>
      </section>
    </AppShell>
  );
}

