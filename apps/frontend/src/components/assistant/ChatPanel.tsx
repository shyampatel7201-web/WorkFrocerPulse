import { useRef, useState } from 'react'

import { useAssistantChat } from '../../api/useAssistantChat'
import { Card } from '../layout/Card'
import { ChatInput } from './ChatInput'
import { ChatMessageBubble, type DisplayMessage } from './ChatMessage'

const SUGGESTIONS = [
  'What is the single highest-ROI automation we should ship next quarter?',
  'Who in Finance is spending the most time on email triage, and what does it cost us per month?',
  'Show me everyone whose repetitive-task share went up week-over-week.',
]

function TypingIndicator() {
  return (
    <div style={{ display: 'flex', gap: 4, padding: '0.5rem 0.75rem' }}>
      {[0, 1, 2].map((i) => (
        <span
          key={i}
          style={{
            width: 6,
            height: 6,
            borderRadius: '50%',
            background: 'var(--text-muted)',
            animation: `typing-bounce 1.2s ${i * 0.15}s infinite ease-in-out`,
          }}
        />
      ))}
      <style>{`@keyframes typing-bounce { 0%, 80%, 100% { opacity: 0.3; transform: translateY(0); } 40% { opacity: 1; transform: translateY(-3px); } }`}</style>
    </div>
  )
}

export function ChatPanel() {
  const [messages, setMessages] = useState<DisplayMessage[]>([])
  const [errorText, setErrorText] = useState<string | null>(null)
  const lastUserMessageRef = useRef<string | null>(null)
  const mutation = useAssistantChat()

  async function send(text: string) {
    setErrorText(null)
    lastUserMessageRef.current = text
    const nextMessages: DisplayMessage[] = [...messages, { role: 'user', content: text }]
    setMessages(nextMessages)

    try {
      const result = await mutation.mutateAsync(nextMessages.map((m) => ({ role: m.role, content: m.content })))
      setMessages((prev) => [...prev, { role: 'assistant', content: result.reply, toolCalls: result.tool_calls }])
    } catch (err) {
      setErrorText((err as Error).message)
    }
  }

  function retry() {
    if (lastUserMessageRef.current) {
      // Drop the failed attempt's trailing user message before resending it,
      // so retry doesn't duplicate it in history.
      setMessages((prev) => prev.slice(0, -1))
      send(lastUserMessageRef.current)
    }
  }

  return (
    <Card title="Ask the data" id="assistant" style={{ height: '100%' }}>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 12, height: '100%', minHeight: 320 }}>
        <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: 10, minHeight: 200 }}>
          {messages.length === 0 && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
              <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Try asking:</p>
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  onClick={() => send(s)}
                  style={{
                    textAlign: 'left',
                    fontSize: '0.75rem',
                    padding: '6px 10px',
                    borderRadius: 'var(--radius-sm)',
                    border: '1px solid var(--gridline)',
                    background: 'var(--surface-2)',
                    color: 'var(--text-secondary)',
                    cursor: 'pointer',
                  }}
                >
                  {s}
                </button>
              ))}
            </div>
          )}
          {messages.map((m, i) => (
            <ChatMessageBubble key={i} message={m} />
          ))}
          {mutation.isPending && <TypingIndicator />}
        </div>

        {errorText && (
          <div
            role="alert"
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: 8,
              fontSize: '0.75rem',
              padding: '0.5rem 0.75rem',
              borderRadius: 'var(--radius-sm)',
              background: 'color-mix(in srgb, var(--status-critical) 10%, transparent)',
              border: '1px solid color-mix(in srgb, var(--status-critical) 35%, transparent)',
              color: 'var(--text-secondary)',
            }}
          >
            <span>{errorText}</span>
            <button
              onClick={retry}
              style={{ background: 'none', border: 'none', color: 'var(--status-critical)', cursor: 'pointer', fontWeight: 600 }}
            >
              Retry
            </button>
          </div>
        )}

        <ChatInput disabled={mutation.isPending} onSend={send} />
      </div>
    </Card>
  )
}