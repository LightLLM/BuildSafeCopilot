'use client'

import { useState } from 'react'
import { ChatInterface } from '@/components/chat-interface'
import { ActionsPanel } from '@/components/actions-panel'
import { Header } from '@/components/header'

export default function Home() {
  const [messages, setMessages] = useState<Array<{
    id: string
    role: 'user' | 'assistant'
    content: string
    citations?: Array<{ id: string; title: string; url: string }>
  }>>([])

  const addMessage = (message: {
    role: 'user' | 'assistant'
    content: string
    citations?: Array<{ id: string; title: string; url: string }>
  }) => {
    setMessages(prev => [...prev, {
      id: Date.now().toString(),
      ...message
    }])
  }

  return (
    <div className="min-h-screen bg-background">
      <Header />
      <div className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2">
            <ChatInterface 
              messages={messages}
              onSendMessage={(content) => addMessage({ role: 'user', content })}
              onReceiveMessage={(content, citations) => addMessage({ role: 'assistant', content, citations })}
            />
          </div>
          <div className="lg:col-span-1">
            <ActionsPanel />
          </div>
        </div>
      </div>
    </div>
  )
}









