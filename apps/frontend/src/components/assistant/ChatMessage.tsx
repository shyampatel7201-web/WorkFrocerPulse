import { useState } from 'react'

import type { ToolCallRecord } from '../../api/types'

export interface DisplayMessage {
  role: 'user' | 'assistant'
  content: string
  toolCalls?: ToolCallRecord[]
}

export function ChatMessageBubble({ message }: { message: DisplayMessage }) {
  const [showSources, setShowSources] = useState(false)
  const isUser = message.role === 'user'

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: isUser ? 'flex-end' : 'flex-start' }}>
      <div
        style={{
          maxWidth: '90%',
          padding: '0.5rem 0.75rem',
          borderRadius: isUser ? '12px 12px 2px 12px' : '12px 12px 12px 2px',
          background: isUser ? 'var(--series-1)' : 'var(--surface-2)',
          color: isUser ? '#fff' : 'var(--text-primary)',
          fontSize: '0.8125rem',
          lineHeight: 1.5,
          whiteSpace: 'pre-wrap',
          border: isUser ? 'none' : '1px solid var(--gridline)',
        }}
      >
        {message.content}
      </div>
      {!isUser && message.toolCalls && message.toolCalls.length > 0 && (
        <div style={{ marginTop: 4 }}>
          <button
            onClick={() => setShowSources((v) => !v)}
            style={{ fontSize: '0.6875rem', color: 'var(--text-muted)', background: 'none', border: 'none', cursor: 'pointer', padding: 0 }}
          >
            {showSources ? 'hide' : 'show'} {message.toolCalls.length} source call{message.toolCalls.length > 1 ? 's' : ''}
          </button>
          {showSources && (
            <div
              style={{
                marginTop: 4,
                display: 'flex',
                flexDirection: 'column',
                gap: 4,
                fontSize: '0.6875rem',
                color: 'var(--text-muted)',
                fontFamily: 'ui-monospace, Consolas, monospace',
              }}
            >
              {message.toolCalls.map((tc, i) => (
                <div key={i} style={{ background: 'var(--surface-2)', border: '1px solid var(--gridline)', borderRadius: 6, padding: '4px 6px' }}>
                  {tc.name}({JSON.stringify(tc.args)})
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
