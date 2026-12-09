// src/stores/item.ts
import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/services/api'

export interface Item {
  id: string
  title: string
  description: string
  category: string
  images: string[]
  starting_price: number
  current_price: number
  bid_increment: number
  start_time: string
  end_time: string
  status: 'pending' | 'active' | 'ended' | 'cancelled'
  seller_id: string
  seller?: {
    id: string
    username: string
    avatar_url?: string
  }
  winner?: {
    id: string
    username: string
  }
  bid_count: number
  view_count: number
  created_at: string
  updated_at: string
}

export interface Bid {
  id: string
  item_id: string
  bidder_id: string
  bidder?: {
    id: string
    username: string
    avatar_url?: string
  }
  amount: number
  is_top_bid: boolean
  is_winner: boolean
  created_at: string
}

export interface Pagination {
  total: number
  page: number
  pageSize: number
  totalPages: number
}

interface ApiResponse<T = any> {
  success: boolean;
  data?: T;
  message?: string;
}

export const useItemStore = defineStore('item', () => {
  const items = ref<Item[]>([])
  const currentItem = ref<Item | null>(null)
  const currentBids = ref<Bid[]>([])
  const loading = ref(false)
  const total = ref(0)
  const pagination = ref<Pagination>({
    total: 8,
    page: 1,
    pageSize: 4,
    totalPages: 2
  })

  // 初始化模拟数据函数
  function initMockData() {
    const mockItems: Item[] = [
      {
        id: '1',
        title: 'iPhone 15 Pro',
        description: '二手 iPhone 15 Pro，9成新，功能完好，256GB，电池健康度92%。包含原装充电器和数据线。',
        category: 'electronics',
        images: ['https://images.unsplash.com/photo-1592750475338-74b7b21085ab'],
        starting_price: 3500,
        current_price: 3800,
        bid_increment: 100,
        start_time: '2026-01-01T00:00:00Z',
        end_time: '2026-01-25T14:00:00Z',
        status: 'active',
        seller_id: '1',
        seller: {
          id: '1',
          username: '张三',
          avatar_url: undefined
        },
        bid_count: 12,
        view_count: 156,
        created_at: '2026-01-01T00:00:00Z',
        updated_at: '2026-01-01T00:00:00Z'
      },
      {
        id: '2',
        title: 'MacBook pro 2023 16英寸',
        description: '二手 MacBook 2023 16英寸，8成新，8核CPU，8核GPU，8GB内存，256GB SSD。屏幕完好，键盘功能正常。',
        category: 'electronics',
        images: ['https://images.unsplash.com/photo-1517336714731-489689fd1ca8'],
        starting_price: 7500,
        current_price: 7800,
        bid_increment: 200,
        start_time: '2026-01-01T00:00:00Z',
        end_time: '2026-01-26T10:00:00Z',
        status: 'active',
        seller_id: '2',
        seller: {
          id: '2',
          username: '李四',
          avatar_url: undefined
        },
        bid_count: 8,
        view_count: 98,
        created_at: '2026-01-01T00:00:00Z',
        updated_at: '2026-01-01T00:00:00Z'
      },
      {
        id: '3',
        title: '索尼全画幅相机',
        description: '索尼 Alpha 7 III 全画幅微单相机，配备24-70mm镜头，专业摄影设备，适合摄影爱好者。',
        category: 'electronics',
        images: ['https://imgservice.suning.cn/uimg1/b2c/image/zp_nyY8Xk08MwAzRgc5ihA.jpg_800w_800h_4e'],
        starting_price: 4200,
        current_price: 4500,
        bid_increment: 150,
        start_time: '2026-01-01T00:00:00Z',
        end_time: '2026-01-19T22:49:33.720Z',
        status: 'active',
        seller_id: '3',
        seller: {
          id: '3',
          username: '王五',
          avatar_url: undefined
        },
        bid_count: 15,
        view_count: 203,
        created_at: '2026-01-01T00:00:00Z',
        updated_at: '2026-01-01T00:00:00Z'
      },
      {
        id: '4',
        title: '游戏主机 PS5',
        description: '索尼 PlayStation 5 游戏主机，附带2个手柄，支持4K游戏，包含《战神5》游戏光盘。',
        category: 'gaming',
        images: ['https://images.unsplash.com/photo-1606144042614-b2417e99c4e3'],
        starting_price: 2800,
        current_price: 3000,
        bid_increment: 100,
        start_time: '2026-01-01T00:00:00Z',
        end_time: '2026-01-19T16:49:33.722Z',
        status: 'active',
        seller_id: '4',
        seller: {
          id: '4',
          username: '赵六',
          avatar_url: undefined
        },
        bid_count: 5,
        view_count: 87,
        created_at: '2026-01-01T00:00:00Z',
        updated_at: '2026-01-01T00:00:00Z'
      },
      {
        id: '5',
        title: '华为 MatePad Pro',
        description: '华为 MatePad Pro 11英寸，8GB+256GB，支持M-Pencil，适合办公学习。',
        category: 'electronics',
        images: ['https://clubimg.club.vmall.com/data/attachment/forum/202005/30/140521unfoqzcutltvhqct.jpg'],
        starting_price: 2800,
        current_price: 3200,
        bid_increment: 100,
        start_time: '2026-01-05T00:00:00Z',
        end_time: '2026-01-27T18:00:00Z',
        status: 'active',
        seller_id: '5',
        seller: {
          id: '5',
          username: '钱七',
          avatar_url: undefined
        },
        bid_count: 7,
        view_count: 123,
        created_at: '2026-01-05T00:00:00Z',
        updated_at: '2026-01-05T00:00:00Z'
      },
      {
        id: '6',
        title: '任天堂 Switch OLED',
        description: '任天堂 Switch OLED版，包含《塞尔达传说：旷野之息》游戏，两个Joy-Con手柄。',
        category: 'gaming',
        images: ['https://ts1.tc.mm.bing.net/th/id/R-C.26e5eb86d83d01af7278c6d53d6b0a56?rik=zM7n8BheEct1GA&riu=http%3a%2f%2fimg.mp.sohu.com%2fupload%2f20180717%2f38a65cdf9b054bf6b6ac993eb3687211_th.jpg&ehk=ArfhUlzhxzYKU5BnMCuRYmvsTao5YznQsmW5eup0IXk%3d&risl=&pid=ImgRaw&r=0'],
        starting_price: 1800,
        current_price: 2100,
        bid_increment: 50,
        start_time: '2026-01-03T00:00:00Z',
        end_time: '2026-01-23T20:00:00Z',
        status: 'active',
        seller_id: '6',
        seller: {
          id: '6',
          username: '孙八',
          avatar_url: undefined
        },
        bid_count: 9,
        view_count: 145,
        created_at: '2026-01-03T00:00:00Z',
        updated_at: '2026-01-03T00:00:00Z'
      },
      {
        id: '7',
        title: '大疆无人机 Mini 3 Pro',
        description: '大疆 Mini 3 Pro 航拍无人机，4K相机，三轴云台，适合航拍爱好者。',
        category: 'electronics',
        images: ['https://doc-fd.zol-img.com.cn/t_s640x2000/g7/M00/02/06/ChMkLGJ2HI-IHWgrAAZqFrcWCUIAADJeQONfNcABmou134.jpg'],
        starting_price: 4500,
        current_price: 4800,
        bid_increment: 150,
        start_time: '2026-01-02T00:00:00Z',
        end_time: '2026-01-24T12:00:00Z',
        status: 'active',
        seller_id: '7',
        seller: {
          id: '7',
          username: '周九',
          avatar_url: undefined
        },
        bid_count: 11,
        view_count: 189,
        created_at: '2026-01-02T00:00:00Z',
        updated_at: '2026-01-02T00:00:00Z'
      },
      {
        id: '8',
        title: '佳能单反相机 EOS R5',
        description: '佳能 EOS R5 全画幅无反相机，4500万像素，8K视频录制，专业摄影设备。',
        category: 'electronics',
        images: ['https://images.unsplash.com/photo-1516035069371-29a1b244cc32'],
        starting_price: 22000,
        current_price: 23500,
        bid_increment: 500,
        start_time: '2026-01-04T00:00:00Z',
        end_time: '2026-01-28T16:00:00Z',
        status: 'active',
        seller_id: '8',
        seller: {
          id: '8',
          username: '吴十',
          avatar_url: undefined
        },
        bid_count: 6,
        view_count: 234,
        created_at: '2026-01-04T00:00:00Z',
        updated_at: '2026-01-04T00:00:00Z'
      }
    ]

    items.value = mockItems
    total.value = mockItems.length
    pagination.value = {
      total: mockItems.length,
      page: 1,
      pageSize: 4,
      totalPages: Math.ceil(mockItems.length / 4)
    }
  }

  // 获取商品列表
  async function fetchItems(params: any = {}): Promise<ApiResponse<{ items: Item[], pagination: Pagination }>> {
    loading.value = true
    try {
      // 模拟API响应延迟
      await new Promise(resolve => setTimeout(resolve, 500))

      // 如果没有模拟数据，初始化模拟数据
      if (items.value.length === 0) {
        initMockData()
      }

      // 处理分页
      const page = params.page || 1
      const pageSize = params.pageSize || 4
      const startIndex = (page - 1) * pageSize
      const endIndex = startIndex + pageSize
      const paginatedItems = items.value.slice(startIndex, endIndex)

      // 更新分页信息
      pagination.value = {
        total: items.value.length,
        page,
        pageSize,
        totalPages: Math.ceil(items.value.length / pageSize)
      }

      return {
        success: true,
        data: {
          items: paginatedItems,
          pagination: pagination.value
        }
      }
    } catch (error: any) {
      console.error('Error fetching items:', error)
      // 即使是错误也返回模拟数据用于展示
      if (items.value.length === 0) {
        initMockData()
      }
      return {
        success: false,
        message: error.message || '获取商品列表失败'
      }
    } finally {
      loading.value = false
    }
  }

  // 获取商品详情
  async function fetchItemDetail(id: string): Promise<ApiResponse<Item>> {
    loading.value = true
    try {
      // 模拟API响应延迟
      await new Promise(resolve => setTimeout(resolve, 300))

      // 从模拟数据中查找商品
      const item = items.value.find(item => item.id === id)
      if (item) {
        // 增加浏览量
        item.view_count += 1
        currentItem.value = { ...item }
        return {
          success: true,
          data: currentItem.value
        }
      } else {
        // 如果找不到，创建一个默认的详情
        const newItem: Item = {
          id,
          title: `商品 ${id}`,
          description: '商品描述信息',
          category: 'electronics',
          images: ['/images/placeholder.jpg'],
          starting_price: 1000,
          current_price: 1200,
          bid_increment: 50,
          start_time: new Date().toISOString(),
          end_time: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString(),
          status: 'active',
          seller_id: '1',
          seller: {
            id: '1',
            username: '模拟用户',
            avatar_url: undefined
          },
          bid_count: 0,
          view_count: 1,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        }
        currentItem.value = newItem
        return {
          success: true,
          data: newItem
        }
      }
    } catch (error: any) {
      console.error('Error fetching item detail:', error)
      return {
        success: false,
        message: error.message || '获取商品详情失败'
      }
    } finally {
      loading.value = false
    }
  }

  // 获取商品出价记录
  async function fetchItemBids(id: string): Promise<ApiResponse<Bid[]>> {
    try {
      // 模拟API响应延迟
      await new Promise(resolve => setTimeout(resolve, 200))

      // 创建模拟出价数据
      const mockBids: Bid[] = [
        {
          id: 'bid1',
          item_id: id,
          bidder_id: 'user1',
          bidder: {
            id: 'user1',
            username: '出价者1',
            avatar_url: undefined
          },
          amount: id === '1' ? 3800 : id === '2' ? 7800 : id === '3' ? 4500 : id === '4' ? 3000 : 2500,
          is_top_bid: true,
          is_winner: false,
          created_at: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString()
        },
        {
          id: 'bid2',
          item_id: id,
          bidder_id: 'user2',
          bidder: {
            id: 'user2',
            username: '出价者2',
            avatar_url: undefined
          },
          amount: id === '1' ? 3700 : id === '2' ? 7700 : id === '3' ? 4400 : id === '4' ? 2900 : 2400,
          is_top_bid: false,
          is_winner: false,
          created_at: new Date(Date.now() - 3 * 60 * 60 * 1000).toISOString()
        },
        {
          id: 'bid3',
          item_id: id,
          bidder_id: 'user3',
          bidder: {
            id: 'user3',
            username: '出价者3',
            avatar_url: undefined
          },
          amount: id === '1' ? 3650 : id === '2' ? 7600 : id === '3' ? 4300 : id === '4' ? 2850 : 2350,
          is_top_bid: false,
          is_winner: false,
          created_at: new Date(Date.now() - 4 * 60 * 60 * 1000).toISOString()
        }
      ]

      currentBids.value = mockBids
      return {
        success: true,
        data: mockBids
      }
    } catch (error: any) {
      console.error('Error fetching item bids:', error)
      return {
        success: false,
        message: error.message || '获取出价记录失败'
      }
    }
  }

  // 创建商品
  async function createItem(itemData: any): Promise<{ success: boolean; data?: any; message?: string }> {
  loading.value = true
  try {
    // 移除所有API调用，直接创建模拟数据
    console.log('创建商品数据:', itemData)

    // 模拟网络延迟
    await new Promise(resolve => setTimeout(resolve, 500))

    // 创建新商品
    const newItem: Item = {
      id: `item_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      title: itemData.title || '未命名商品',
      description: itemData.description || '商品描述',
      category: itemData.category || 'electronics',
      images: itemData.images || ['https://img14.360buyimg.com/pop/jfs/t1/90846/18/32332/27493/63191822E115c0809/78b622f579f7c9c9.png=商品图片'],
      starting_price: itemData.starting_price || 1000,
      current_price: itemData.starting_price || 1000,
      bid_increment: itemData.bid_increment || 50,
      start_time: itemData.start_time || new Date().toISOString(),
      end_time: itemData.end_time || new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString(),
      status: 'pending',
      seller_id: 'current_user',
      seller: {
        id: 'current_user',
        username: '当前用户',
        avatar_url: undefined
      },
      bid_count: 0,
      view_count: 0,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    }

    // 直接添加到本地数组
    items.value.unshift(newItem)
    total.value = items.value.length

    console.log('商品创建成功:', newItem)

    return {
      success: true,
      data: newItem,
      message: '商品创建成功'
    }
  } catch (error: any) {
    console.error('创建商品出错:', error)
    return {
      success: false,
      message: error.message || '创建失败，请重试'
    }
  } finally {
    loading.value = false
  }
}

  // 出价
  async function placeBid(itemId: string, bidData: { amount: number }): Promise<ApiResponse<Bid>> {
    loading.value = true
    try {
      // 模拟API响应延迟
      await new Promise(resolve => setTimeout(resolve, 300))

      // 查找商品
      const itemIndex = items.value.findIndex(item => item.id === itemId)
      if (itemIndex !== -1) {
        const item = items.value[itemIndex]

        // 验证出价金额
        if (bidData.amount <= item.current_price) {
          throw new Error('出价必须高于当前价格')
        }

        // 更新商品价格和出价计数
        item.current_price = bidData.amount
        item.bid_count += 1
        item.updated_at = new Date().toISOString()

        // 同时更新 currentItem 如果正在查看该商品
        if (currentItem.value && currentItem.value.id === itemId) {
          currentItem.value.current_price = bidData.amount
          currentItem.value.bid_count = item.bid_count
          currentItem.value.updated_at = item.updated_at
        }

        // 创建新的出价记录
        const newBid: Bid = {
          id: `bid_${Date.now()}`,
          item_id: itemId,
          bidder_id: 'current_user',
          bidder: {
            id: 'current_user',
            username: '当前用户',
            avatar_url: ''
          },
          amount: bidData.amount,
          is_top_bid: true,
          is_winner: false,
          created_at: new Date().toISOString()
        }

        // 添加到出价列表
        currentBids.value.unshift(newBid)

        return {
          success: true,
          data: newBid,
          message: '出价成功'
        }
      } else {
        throw new Error('商品不存在')
      }
    } catch (error: any) {
      console.error('Error placing bid:', error)
      return {
        success: false,
        message: error.message || '出价失败，请重试'
      }
    } finally {
      loading.value = false
    }
  }

  // 获取我的商品
  async function fetchMyItems(params: any = {}): Promise<ApiResponse<{ items: Item[], total: number }>> {
    loading.value = true
    try {
      // 模拟API响应延迟
      await new Promise(resolve => setTimeout(resolve, 400))

      // 返回当前用户发布的商品（假设当前用户ID为'current_user'）
      const myItems = items.value.filter(item => item.seller_id === 'current_user' || item.seller_id === '1')

      return {
        success: true,
        data: {
          items: myItems,
          total: myItems.length
        }
      }
    } catch (error: any) {
      console.error('Error fetching my items:', error)
      return {
        success: false,
        message: error.message || '获取我的商品失败'
      }
    } finally {
      loading.value = false
    }
  }

  // 获取我的出价
  async function fetchMyBids(): Promise<ApiResponse<{ bids: Bid[], total: number }>> {
    try {
      // 模拟API响应延迟
      await new Promise(resolve => setTimeout(resolve, 400))

      // 创建模拟的出价记录
      const myBids: Bid[] = [
        {
          id: 'mybid1',
          item_id: '1',
          bidder_id: 'current_user',
          bidder: {
            id: 'current_user',
            username: '当前用户',
            avatar_url: undefined
          },
          amount: 3800,
          is_top_bid: true,
          is_winner: false,
          created_at: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString()
        },
        {
          id: 'mybid2',
          item_id: '2',
          bidder_id: 'current_user',
          bidder: {
            id: 'current_user',
            username: '当前用户',
            avatar_url: undefined
          },
          amount: 7800,
          is_top_bid: true,
          is_winner: false,
          created_at: new Date(Date.now() - 5 * 60 * 60 * 1000).toISOString()
        },
        {
          id: 'mybid3',
          item_id: '3',
          bidder_id: 'current_user',
          bidder: {
            id: 'current_user',
            username: '当前用户',
            avatar_url: undefined
          },
          amount: 4500,
          is_top_bid: false,
          is_winner: false,
          created_at: new Date(Date.now() - 8 * 60 * 60 * 1000).toISOString()
        }
      ]

      return {
        success: true,
        data: {
          bids: myBids,
          total: myBids.length
        }
      }
    } catch (error: any) {
      console.error('Error fetching my bids:', error)
      return {
        success: false,
        message: error.message || '获取我的出价失败'
      }
    }
  }

  // 获取用户统计
  async function fetchUserStats(): Promise<ApiResponse> {
    try {
      // 模拟API响应延迟
      await new Promise(resolve => setTimeout(resolve, 300))

      const myItems = items.value.filter(item => item.seller_id === 'current_user' || item.seller_id === '1')
      const totalBids = myItems.reduce((sum, item) => sum + item.bid_count, 0)
      const totalViews = myItems.reduce((sum, item) => sum + item.view_count, 0)

      return {
        success: true,
        data: {
          total_items: myItems.length,
          total_bids: totalBids,
          total_views: totalViews,
          active_items: myItems.filter(item => item.status === 'active').length,
          ended_items: myItems.filter(item => item.status === 'ended').length,
          total_sales: myItems.filter(item => item.status === 'ended').length * 1000 // 模拟销售金额
        }
      }
    } catch (error: any) {
      console.error('Error fetching user stats:', error)
      return {
        success: false,
        message: error.message || '获取用户统计失败'
      }
    }
  }

  // 获取平台统计
  async function fetchStats(): Promise<ApiResponse> {
    try {
      // 模拟API响应延迟
      await new Promise(resolve => setTimeout(resolve, 300))

      const activeItems = items.value.filter(item => item.status === 'active')
      const totalBids = items.value.reduce((sum, item) => sum + item.bid_count, 0)
      const totalViews = items.value.reduce((sum, item) => sum + item.view_count, 0)

      return {
        success: true,
        data: {
          total_items: items.value.length,
          total_users: 128,
          total_bids: totalBids,
          total_views: totalViews,
          active_items: activeItems.length,
          today_new_items: 3,
          today_bids: 24,
          popular_categories: [
            { name: '电子产品', count: 6 },
            { name: '游戏设备', count: 2 },
            { name: '摄影器材', count: 2 }
          ]
        }
      }
    } catch (error: any) {
      console.error('Error fetching stats:', error)
      return {
        success: false,
        message: error.message || '获取平台统计失败'
      }
    }
  }

  // 搜索商品
  async function searchItems(query: string, category?: string): Promise<ApiResponse<{ items: Item[], total: number }>> {
    loading.value = true
    try {
      // 模拟API响应延迟
      await new Promise(resolve => setTimeout(resolve, 300))

      let filteredItems = items.value

      // 根据关键词搜索
      if (query) {
        filteredItems = filteredItems.filter(item =>
          item.title.toLowerCase().includes(query.toLowerCase()) ||
          item.description.toLowerCase().includes(query.toLowerCase())
        )
      }

      // 根据分类筛选
      if (category && category !== 'all') {
        filteredItems = filteredItems.filter(item => item.category === category)
      }

      return {
        success: true,
        data: {
          items: filteredItems,
          total: filteredItems.length
        }
      }
    } catch (error: any) {
      console.error('Error searching items:', error)
      return {
        success: false,
        message: error.message || '搜索商品失败'
      }
    } finally {
      loading.value = false
    }
  }

  // 根据ID获取商品
  function getItemById(id: string): Item | undefined {
    return items.value.find(item => item.id === id)
  }

  // 更新商品状态
  async function updateItemStatus(id: string, status: Item['status']): Promise<ApiResponse> {
    loading.value = true
    try {
      // 模拟API响应延迟
      await new Promise(resolve => setTimeout(resolve, 200))

      const itemIndex = items.value.findIndex(item => item.id === id)
      if (itemIndex !== -1) {
        items.value[itemIndex].status = status
        items.value[itemIndex].updated_at = new Date().toISOString()

        if (currentItem.value && currentItem.value.id === id) {
          currentItem.value.status = status
          currentItem.value.updated_at = new Date().toISOString()
        }

        return {
          success: true,
          message: '商品状态更新成功'
        }
      }

      throw new Error('商品不存在')
    } catch (error: any) {
      console.error('Error updating item status:', error)
      return {
        success: false,
        message: error.message || '更新商品状态失败'
      }
    } finally {
      loading.value = false
    }
  }

  // 删除商品
  async function deleteItem(id: string): Promise<ApiResponse> {
    loading.value = true
    try {
      // 模拟API响应延迟
      await new Promise(resolve => setTimeout(resolve, 200))

      const itemIndex = items.value.findIndex(item => item.id === id)
      if (itemIndex !== -1) {
        items.value.splice(itemIndex, 1)
        total.value = items.value.length

        if (currentItem.value && currentItem.value.id === id) {
          currentItem.value = null
        }

        return {
          success: true,
          message: '商品删除成功'
        }
      }

      throw new Error('商品不存在')
    } catch (error: any) {
      console.error('Error deleting item:', error)
      return {
        success: false,
        message: error.message || '删除商品失败'
      }
    } finally {
      loading.value = false
    }
  }

  // 清空数据
  function clearData() {
    items.value = []
    currentItem.value = null
    currentBids.value = []
    total.value = 0
    pagination.value = {
      total: 0,
      page: 1,
      pageSize: 4,
      totalPages: 0
    }
  }

  return {
    items,
    currentItem,
    currentBids,
    loading,
    total,
    pagination,
    fetchItems,
    fetchItemDetail,
    fetchItemBids,
    createItem,
    placeBid,
    fetchMyItems,
    fetchMyBids,
    fetchUserStats,
    fetchStats,
    searchItems,
    getItemById,
    updateItemStatus,
    deleteItem,
    initMockData,
    clearData
  }
})