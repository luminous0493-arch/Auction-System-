import { ref } from 'vue'
import { ElNotification } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { useNotificationStore } from '@/stores/notification'

interface WebSocketMessage {
  type: string
  data: any
}

class WebSocketService {
  private ws: WebSocket | null = null
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 3000
  private messageHandlers: Map<string, ((data: any) => void)[]> = new Map()
  private isConnected = ref(false)

  constructor() {
    this.connect()
  }

  private connect() {
    const authStore = useAuthStore()
    const token = authStore.token

    if (!token) {
      console.log('No token available, skipping WebSocket connection')
      return
    }

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = (import.meta as any).env.VITE_API_URL || window.location.host
    const wsUrl = `${protocol}//${host}/ws?token=${token}`

    try {
      this.ws = new WebSocket(wsUrl)

      this.ws.onopen = () => {
        console.log('WebSocket connected')
        this.isConnected.value = true
        this.reconnectAttempts = 0
      }

      this.ws.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data)
          this.handleMessage(message)
        } catch (error) {
          console.error('Error parsing WebSocket message:', error)
        }
      }

      this.ws.onerror = (error) => {
        console.error('WebSocket error:', error)
      }

      this.ws.onclose = () => {
        console.log('WebSocket disconnected')
        this.isConnected.value = false
        this.attemptReconnect()
      }
    } catch (error) {
      console.error('Error creating WebSocket connection:', error)
      this.attemptReconnect()
    }
  }

  private handleMessage(message: WebSocketMessage) {
    const { type, data } = message

    switch (type) {
      case 'bid_update':
        this.handleBidUpdate(data)
        break
      case 'auction_status':
        this.handleAuctionStatus(data)
        break
      case 'notification':
        this.handleNotification(data)
        break
      case 'price_update':
        this.handlePriceUpdate(data)
        break
      default:
        console.log('Unknown message type:', type)
    }

    const handlers = this.messageHandlers.get(type)
    if (handlers) {
      handlers.forEach(handler => handler(data))
    }
  }

  private handleBidUpdate(data: any) {
    console.log('Bid update received:', data)
    
    if (data.is_new_bid) {
      ElNotification({
        title: '新出价',
        message: `用户 ${data.bidder_username} 对 "${data.item_title}" 出价 ¥${data.amount}`,
        type: 'info',
        duration: 3000,
      })
    }
  }

  private handleAuctionStatus(data: any) {
    console.log('Auction status update received:', data)
    
    if (data.status === 'ended') {
      ElNotification({
        title: '拍卖结束',
        message: `"${data.item_title}" 拍卖已结束`,
        type: 'success',
        duration: 5000,
      })
    }
  }

  private handleNotification(data: any) {
    console.log('Notification received:', data)
    
    const notificationStore = useNotificationStore()
    notificationStore.addNotification(data)

    ElNotification({
      title: data.title || '通知',
      message: data.message,
      type: data.type || 'info',
      duration: data.duration || 3000,
    })
  }

  private handlePriceUpdate(data: any) {
    console.log('Price update received:', data)
  }

  private attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`)
      
      setTimeout(() => {
        this.connect()
      }, this.reconnectDelay)
    } else {
      console.log('Max reconnection attempts reached')
    }
  }

  public send(type: string, data: any) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ type, data }))
    } else {
      console.warn('WebSocket is not connected')
    }
  }

  public on(type: string, handler: (data: any) => void) {
    if (!this.messageHandlers.has(type)) {
      this.messageHandlers.set(type, [])
    }
    this.messageHandlers.get(type)!.push(handler)
  }

  public off(type: string, handler: (data: any) => void) {
    const handlers = this.messageHandlers.get(type)
    if (handlers) {
      const index = handlers.indexOf(handler)
      if (index > -1) {
        handlers.splice(index, 1)
      }
    }
  }

  public disconnect() {
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }

  public getConnectionStatus() {
    return this.isConnected.value
  }
}

let wsService: WebSocketService | null = null

export function useWebSocket() {
  if (!wsService) {
    wsService = new WebSocketService()
  }

  const connect = () => {
    if (!wsService) {
      wsService = new WebSocketService()
    }
  }

  const disconnect = () => {
    if (wsService) {
      wsService.disconnect()
      wsService = null
    }
  }

  const send = (type: string, data: any) => {
    wsService?.send(type, data)
  }

  const on = (type: string, handler: (data: any) => void) => {
    wsService?.on(type, handler)
  }

  const off = (type: string, handler: (data: any) => void) => {
    wsService?.off(type, handler)
  }

  const isConnected = () => {
    return wsService?.getConnectionStatus() ?? false
  }

  return {
    connect,
    disconnect,
    send,
    on,
    off,
    isConnected,
  }
}

export default wsService
