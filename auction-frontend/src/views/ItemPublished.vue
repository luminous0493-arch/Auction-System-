<template>
  <div class="item-published-page">
    <!-- 成功提示 -->
    <div class="success-section">
      <div class="success-icon">
        <el-icon><Check /></el-icon>
      </div>
      <h1 class="success-title">商品发布成功！</h1>
      <p class="success-message">您的商品已成功发布，正在审核中</p>

      <div class="action-buttons">
        <el-button type="primary" @click="goToItemDetail" size="large">
          <el-icon><View /></el-icon>
          查看商品详情
        </el-button>
        <el-button @click="goToHome" size="large">
          <el-icon><HomeFilled /></el-icon>
          返回首页
        </el-button>
        <el-button type="success" @click="createAnother" size="large">
          <el-icon><Plus /></el-icon>
          再发布一件
        </el-button>
      </div>
    </div>

    <div class="preview-container">
  <!-- 商品卡片预览 -->
  <div class="preview-section">
    <h2 class="section-title">您的商品预览</h2>

    <div class="item-card">
      <!-- 图片部分 -->
      <div class="item-images">
        <el-carousel height="300px">
          <el-carousel-item>
            <el-image
              src="https://dsfs.oppo.com/archives/201806/201806050706115b1679a702ee6.jpg"
              fit="cover"
              class="item-image"
            />
          </el-carousel-item>
        </el-carousel>
      </div>

      <!-- 商品信息 -->
      <div class="item-info">
        <div class="item-header">
          <h3 class="item-title">手机</h3>
          <el-tag type="warning" size="small">拍卖中</el-tag>
        </div>

        <div class="item-description">
          <p>oppo手机</p>
        </div>

        <div class="item-details">
          <div class="detail-row">
            <span class="detail-label">起拍价：</span>
            <span class="detail-value price">¥2000</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">当前价格：</span>
            <span class="detail-value price">¥2000</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">加价幅度：</span>
            <span class="detail-value">¥100</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">结束时间：</span>
            <span class="detail-value">2026年01月27日 17:45</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>

    <!-- 下一步提示 -->
    <div class="next-steps">
      <h2 class="section-title">接下来您可以</h2>
      <div class="steps-grid">
        <div class="step-card">
          <div class="step-icon">
            <el-icon><Share /></el-icon>
          </div>
          <h3 class="step-title">分享商品</h3>
          <p class="step-description">将商品分享给朋友，吸引更多买家</p>
        </div>
        <div class="step-card">
          <div class="step-icon">
            <el-icon><Bell /></el-icon>
          </div>
          <h3 class="step-title">设置提醒</h3>
          <p class="step-description">设置拍卖结束提醒，不错过重要时刻</p>
        </div>
        <div class="step-card">
          <div class="step-icon">
            <el-icon><Setting /></el-icon>
          </div>
          <h3 class="step-title">管理商品</h3>
          <p class="step-description">在"我的商品"中管理您的所有拍卖</p>
        </div>
      </div>
    </div>

    <!-- 相关推荐 -->
    <div class="recommended-section">
      <h2 class="section-title">您可能还喜欢</h2>
      <div class="recommended-items">
        <div class="recommended-item" v-for="relatedItem in relatedItems" :key="relatedItem.id">
          <el-image
            :src="relatedItem.images[0]"
            fit="cover"
            class="recommended-image"
          />
          <div class="recommended-info">
            <h4 class="recommended-title">{{ relatedItem.title }}</h4>
            <div class="recommended-price">¥{{ relatedItem.current_price }}</div>
            <el-button type="text" size="small" @click="viewItem(relatedItem.id)">
              查看详情
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Check,
  View,
  HomeFilled,
  Plus,
  Picture,
  PriceTag,
  Share,
  Bell,
  Setting
} from '@element-plus/icons-vue'
import { useItemStore } from '@/stores/item'
import dayjs from 'dayjs'

const router = useRouter()
const itemStore = useItemStore()

// 从路由参数中获取商品ID
const route = useRoute()
const itemId = ref('')
const item = ref<any>({})
const relatedItems = ref<any[]>([])

// 初始化
onMounted(() => {
  // 从路由参数获取商品ID
  itemId.value = route.params.id as string

  if (itemId.value) {
    // 获取商品详情
    loadItemDetail(itemId.value)
    // 获取相关商品
    loadRelatedItems()
  } else {
    // 如果没有ID，从store获取最后一个创建的商品
    const lastItem = itemStore.items[0]
    if (lastItem) {
      item.value = lastItem
      itemId.value = lastItem.id
      loadRelatedItems()
    } else {
      ElMessage.error('未找到商品信息')
      router.push('/')
    }
  }
})

// 加载商品详情
const loadItemDetail = async (id: string) => {
  try {
    const response = await itemStore.fetchItemDetail(id)
    if (response.success && response.data) {
      item.value = response.data
    }
  } catch (error) {
    console.error('加载商品详情失败:', error)
  }
}

// 加载相关商品
const loadRelatedItems = () => {
  // 从store中获取同分类的商品（排除当前商品）
  const allItems = itemStore.items
  relatedItems.value = allItems
    .filter(i => i.id !== itemId.value && i.category === item.value.category)
    .slice(0, 4)

  // 如果相关商品不足，补充其他商品
  if (relatedItems.value.length < 4) {
    const otherItems = allItems
      .filter(i => i.id !== itemId.value && !relatedItems.value.some(ri => ri.id === i.id))
      .slice(0, 4 - relatedItems.value.length)
    relatedItems.value = [...relatedItems.value, ...otherItems]
  }
}

// 格式化时间
const formatTime = (time: string) => {
  return dayjs(time).format('YYYY年MM月DD日 HH:mm')
}

// 跳转到商品详情页
const goToItemDetail = () => {
  if (itemId.value) {
    router.push('/items')
  }
}

// 返回首页
const goToHome = () => {
  router.push('/home')
}

// 再发布一件
const createAnother = () => {
  router.push('/items/create')
}

// 查看其他商品
const viewItem = (id: string) => {
  router.push('/items')
}
</script>

<style scoped lang="scss">
.item-published-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 40px 20px;
}

.success-section {
  text-align: center;
  padding: 60px 20px;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  border-radius: 20px;
  margin-bottom: 40px;
}

.success-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto 20px;
  background: var(--el-color-success);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;

  .el-icon {
    font-size: 40px;
    color: white;
  }
}

.success-title {
  font-size: 36px;
  font-weight: bold;
  color: var(--el-text-color-primary);
  margin-bottom: 10px;
}

.success-message {
  font-size: 18px;
  color: var(--el-text-color-secondary);
  margin-bottom: 30px;
}

.action-buttons {
  display: flex;
  justify-content: center;
  gap: 20px;
  margin-top: 30px;

  .el-button {
    min-width: 180px;
    height: 48px;
    font-size: 16px;

    .el-icon {
      margin-right: 8px;
    }
  }
}

.section-title {
  font-size: 28px;
  font-weight: bold;
  color: var(--el-text-color-primary);
  margin-bottom: 30px;
  text-align: center;
}

.preview-section {
  margin-bottom: 60px;
}

.item-card {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 40px;
  background: white;
  border-radius: 20px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  padding: 30px;

  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
}

.item-images {
  .no-image {
    width: 100%;
    height: 300px;
    background: var(--el-bg-color-page);
    border-radius: 10px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: var(--el-text-color-placeholder);

    .el-icon {
      font-size: 60px;
      margin-bottom: 20px;
    }
  }
}

.item-info {
  .item-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 20px;
  }

  .item-title {
    font-size: 24px;
    font-weight: bold;
    color: var(--el-text-color-primary);
    margin: 0;
    flex: 1;
  }

  .item-description {
    margin-bottom: 30px;

    p {
      font-size: 16px;
      line-height: 1.6;
      color: var(--el-text-color-regular);
    }
  }

  .item-details {
    margin-bottom: 30px;

    .detail-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 12px 0;
      border-bottom: 1px solid var(--el-border-color-light);

      &:last-child {
        border-bottom: none;
      }
    }

    .detail-label {
      font-size: 16px;
      color: var(--el-text-color-secondary);
    }

    .detail-value {
      font-size: 16px;
      color: var(--el-text-color-primary);

      &.price {
        font-size: 20px;
        font-weight: bold;
        color: var(--el-color-primary);
      }
    }
  }

  .item-stats {
    display: flex;
    gap: 30px;

    .stat-item {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 14px;
      color: var(--el-text-color-secondary);

      .el-icon {
        color: var(--el-color-primary);
      }
    }
  }
}

.next-steps {
  margin-bottom: 60px;
}

.steps-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 30px;
}

.step-card {
  background: white;
  border-radius: 15px;
  padding: 30px;
  text-align: center;
  box-shadow: 0 5px 20px rgba(0, 0, 0, 0.05);
  transition: transform 0.3s, box-shadow 0.3s;

  &:hover {
    transform: translateY(-5px);
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
  }
}

.step-icon {
  width: 60px;
  height: 60px;
  margin: 0 auto 20px;
  background: var(--el-color-primary-light-9);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;

  .el-icon {
    font-size: 28px;
    color: var(--el-color-primary);
  }
}

.step-title {
  font-size: 20px;
  font-weight: bold;
  color: var(--el-text-color-primary);
  margin-bottom: 10px;
}

.step-description {
  font-size: 14px;
  color: var(--el-text-color-secondary);
  line-height: 1.5;
}

.recommended-section {
  .recommended-items {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 30px;
  }

  .recommended-item {
    background: white;
    border-radius: 15px;
    overflow: hidden;
    box-shadow: 0 5px 20px rgba(0, 0, 0, 0.05);
    transition: transform 0.3s;

    &:hover {
      transform: translateY(-5px);
    }
  }

  .recommended-image {
    width: 100%;
    height: 200px;
  }

  .recommended-info {
    padding: 20px;
  }

  .recommended-title {
    font-size: 16px;
    font-weight: bold;
    color: var(--el-text-color-primary);
    margin-bottom: 10px;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  .recommended-price {
    font-size: 18px;
    font-weight: bold;
    color: var(--el-color-primary);
    margin-bottom: 10px;
  }
}
</style>