<template>
  <div class="auction-list">
    <h2>拍卖商品列表</h2>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading">
      正在加载商品...
    </div>

    <!-- 商品列表 -->
    <div v-else class="items-grid">
      <div v-for="item in items" :key="item.id" class="item-card">
        <!-- 商品图片 -->
        <div class="item-image">
          <img :src="item.images[0] || '/images/placeholder.jpg'" :alt="item.title">
          <span class="item-status" :class="item.status">
            {{ getStatusText(item.status) }}
          </span>
        </div>

        <!-- 商品信息 -->
        <div class="item-info">
          <h3 class="item-title">{{ item.title }}</h3>
          <p class="item-description">{{ item.description }}</p>

          <div class="item-meta">
            <div class="item-price">
              <span class="label">当前价格：</span>
              <span class="value">¥{{ item.current_price }}</span>
            </div>
            <div class="item-starting-price">
              <span class="label">起拍价：</span>
              <span class="value">¥{{ item.starting_price }}</span>
            </div>
          </div>

          <div class="item-stats">
            <div class="stat">
              <el-icon><View /></el-icon>
              <span>{{ item.view_count }} 浏览</span>
            </div>
            <div class="stat">
              <el-icon><ShoppingBag /></el-icon>
              <span>{{ item.bid_count }} 出价</span>
            </div>
          </div>

          <div class="item-seller">
            <span class="label">卖家：</span>
            <span class="seller-name">{{ item.seller?.username || '未知' }}</span>
          </div>

          <div class="item-time">
            <span class="label">结束时间：</span>
            <span class="time">{{ formatTime(item.end_time) }}</span>
          </div>

          <div class="item-actions">
            <el-button type="primary" size="small" @click="viewItem(item.id)">
              查看详情
            </el-button>
            <el-button type="success" size="small" @click="placeBid(item.id)">
              立即出价
            </el-button>
          </div>
        </div>
      </div>
    </div>

    <!-- 分页 -->
    <div v-if="total > 0" class="pagination">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="prev, pager, next, jumper"
        @current-change="handlePageChange"
      />
    </div>

    <!-- 空状态 -->
    <div v-if="!loading && items.length === 0" class="empty-state">
      <el-empty description="暂无拍卖商品">
        <el-button type="primary" @click="createNewItem">发布商品</el-button>
      </el-empty>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useItemStore } from '@/stores/item'
import { View, ShoppingBag } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const itemStore = useItemStore()

// 响应式数据
const items = ref<any[]>([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(4)

// 获取状态文本
function getStatusText(status: string) {
  const statusMap: Record<string, string> = {
    'pending': '待开始',
    'active': '竞拍中',
    'ended': '已结束',
    'cancelled': '已取消'
  }
  return statusMap[status] || status
}

// 格式化时间
function formatTime(timeString: string) {
  try {
    return new Date(timeString).toLocaleString('zh-CN')
  } catch {
    return timeString
  }
}

// 加载商品数据
async function loadItems() {
  loading.value = true
  try {
    // 调用store中的fetchItems方法
    const response = await itemStore.fetchItems({
      page: currentPage.value,
      pageSize: pageSize.value
    })

    // 如果有API响应，使用API数据
    if (response && response.data) {
      items.value = response.data.items || []
      total.value = response.data.pagination?.total || items.value.length
    } else {
      // 否则使用store中的数据
      items.value = itemStore.items
      total.value = itemStore.total
    }

  } catch (error) {
    ElMessage.error('加载商品失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 页面切换
function handlePageChange(page: number) {
  currentPage.value = page
  loadItems()
}

// 查看商品详情
function viewItem(id: string) {
  router.push(`/items/${id}`)
}

// 出价
function placeBid(id: string) {
  router.push(`/items/${id}`)
}

// 创建新商品
function createNewItem() {
  router.push('/items/create')
}

// 组件挂载时加载数据
onMounted(() => {
  loadItems()

  // 如果store中没有数据，直接调用初始化方法
  if (itemStore.items.length === 0) {
    itemStore.initMockData()
    items.value = itemStore.items
    total.value = itemStore.total
    loading.value = false
  }
})
</script>

<style scoped>
.auction-list {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.auction-list h2 {
  margin-bottom: 24px;
  color: #333;
  text-align: center;
}

.loading {
  text-align: center;
  padding: 40px;
  color: #666;
}

.items-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 24px;
  margin-bottom: 32px;
}

.item-card {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.3s ease;
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.item-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.item-image {
  position: relative;
  height: 200px;
  overflow: hidden;
}

.item-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.item-status {
  position: absolute;
  top: 10px;
  right: 10px;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  color: white;
}

.item-status.active {
  background-color: #67c23a;
}

.item-status.pending {
  background-color: #909399;
}

.item-status.ended {
  background-color: #f56c6c;
}

.item-info {
  padding: 16px;
}

.item-title {
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 8px;
  color: #303133;
  line-height: 1.4;
}

.item-description {
  font-size: 14px;
  color: #606266;
  margin-bottom: 12px;
  line-height: 1.5;
  height: 42px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.item-meta {
  display: flex;
  justify-content: space-between;
  margin-bottom: 12px;
  padding: 8px 0;
  border-top: 1px solid #f0f0f0;
  border-bottom: 1px solid #f0f0f0;
}

.item-price, .item-starting-price {
  display: flex;
  flex-direction: column;
}

.item-price .value {
  font-size: 18px;
  font-weight: bold;
  color: #f56c6c;
}

.item-starting-price .value {
  font-size: 14px;
  color: #909399;
  text-decoration: line-through;
}

.label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 2px;
}

.item-stats {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
  font-size: 12px;
  color: #606266;
}

.stat {
  display: flex;
  align-items: center;
  gap: 4px;
}

.item-seller, .item-time {
  font-size: 13px;
  color: #606266;
  margin-bottom: 8px;
}

.seller-name {
  color: #409eff;
  font-weight: 500;
}

.item-actions {
  display: flex;
  gap: 8px;
  margin-top: 16px;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 32px;
}

.empty-state {
  padding: 60px 0;
}
</style>