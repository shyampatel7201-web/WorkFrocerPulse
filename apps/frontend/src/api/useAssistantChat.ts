import { useMutation } from '@tanstack/react-query'

import { postChat } from './client'
import type { ChatMessage } from './types'

export function useAssistantChat() {
  return useMutation({
    mutationFn: (messages: ChatMessage[]) => postChat(messages),
  })
}