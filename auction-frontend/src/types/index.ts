// src/types/item.ts
export interface Item {
  id: string
  title: string
  description: string
  category: string
  condition: string
  start_price: number
  current_price: number
  reserve_price?: number | null
  buy_now_price?: number | null
  start_time: string
  end_time: string
  status: string
  seller_id: string
  winner_id?: string | null
  created_at: string
  images: string[]
  bid_count: number
}

export interface ItemCreate {
  title: string
  description: string
  category: string
  condition: string
  start_price: number
  reserve_price?: number
  buy_now_price?: number
  end_time: string
  images: string[]
}

export interface ItemUpdate {
  title?: string
  description?: string
  category?: string
  condition?: string
  start_price?: number
  reserve_price?: number | null
  buy_now_price?: number | null
  end_time?: string
  status?: string
}