import { useState, type KeyboardEvent } from 'react'

const MAX_LENGTH = 500

export function ChatInput({ disabled, onSend }: { disabled: boolean; onSend: (text: string) => void }) {
  const [value, setValue] = useState('')

  function submit() {
    const trimmed = value.trim()
    if (!trimmed || disabled) return
    onSend(trimmed.slice(0, MAX_LENGTH))
    setValue('')
  }

  function handleKeyDown(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      submit()
    }
  }

  return (
    <div style={{ display: 'flex', gap: 8, alignItems: 'flex-end' }}>
      <textarea
        value={value}
        onChange={(e) => setValue(e.target.value.slice(0, MAX_LENGTH))}
        onKeyDown={handleKeyDown}
        placeholder="Ask about time, cost, or automation priorities…"
        rows={1}
        maxLength={MAX_LENGTH}
        aria-label="Message the assistant"
        style={{
          flex: 1,
          resize: 'none',
          fontSize: '0.8125rem',
          fontFamily: 'inherit',
          padding: '8px 10px',
          borderRadius: 'var(--radius-sm)',
          border: '1px solid var(--gridline)',
          background: 'var(--surface-2)',
          color: 'var(--text-primary)',
          maxHeight: 80,
        }}
      />
      <button
        onClick={submit}
        disabled={disabled || !value.trim()}
        style={{
          fontSize: '0.8125rem',
          padding: '8px 14px',
          borderRadius: 'var(--radius-sm)',
          border: 'none',
          background: disabled || !value.trim() ? 'var(--gridline)' : 'var(--series-1)',
          color: disabled || !value.trim() ? 'var(--text-muted)' : '#fff',
          cursor: disabled || !value.trim() ? 'not-allowed' : 'pointer',
        }}
      >
        Send
      </button>
    </div>
  )
}