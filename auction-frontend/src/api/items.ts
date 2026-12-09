import request from '@/utils/request'
import type { Item, ItemCreate, ItemUpdate } from '@/types'

export const itemApi = {
  getList(params?: {
    status?: string
    category?: string
    seller_id?: string
    search?: string
    page?: number
    page_size?: number
  }) {
    return request.get<{
      items: Item[]
      total: number
      page: number
      page_size: number
      total_pages: number
    }>('/items', { params })
  },

  getDetail(id: string) {
    return request.get<Item>(`/items/${id}`)
  },

  create(data: ItemCreate) {
    return request.post<Item>('/items/', data)
  },

  update(id: string, data: ItemUpdate) {
    return request.put<Item>(`/items/${id}`, data)
  },

  delete(id: string) {
    return request.delete(`/items/${id}`)
  },

  getUserItems(params?: { include_ended?: boolean }) {
    return request.get<Item[]>('/items/user/items', { params })
  },

  getUserBids() {
    return request.get<Item[]>('/items/user/bids')
  },

  getBills(id: string, params?: { page?: number; page_size?: number }) {
    return request.get<{ bids: any[]; total: number; page: number; page_size: number }>(
      `/items/${id}/bids`,
      { params }
    )
  },
}
