import request from '@/utils/request'
import type { Bid } from '@/types'

export const bidApi = {
  create(itemId: string, amount: number) {
    return request.post<Bid>('/bids/', { item_id: itemId, amount })
  },

  getItemBills(itemId: string, params?: { page?: number; page_size?: number }) {
    return request.get<{
      bids: Bid[]
      total: number
      page: number
      page_size: number
      total_pages: number
    }>(`/items/${itemId}/bids`, { params })
  },
}
