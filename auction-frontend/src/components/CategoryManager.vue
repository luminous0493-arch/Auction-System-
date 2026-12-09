<template>
  <div class="category-manager">
    <el-dialog
      v-model="dialogVisible"
      title="分类管理"
      width="500px"
      :before-close="handleClose"
    >
      <div class="manager-content">
        <!-- 添加分类 -->
        <div class="add-category">
          <el-input
            v-model="newCategoryName"
            placeholder="输入新分类名称"
            class="category-input"
            @keyup.enter="addCategory"
          >
            <template #append>
              <el-button @click="addCategory" :icon="Plus" />
            </template>
          </el-input>
        </div>

        <!-- 分类列表 -->
        <div class="category-list">
          <div v-for="category in categories" :key="category.id" class="category-item">
            <span>{{ category.name }}</span>
            <div class="actions">
              <el-button
                type="danger"
                size="small"
                :icon="Delete"
                @click="deleteCategory(category.id)"
                circle
              />
            </div>
          </div>
        </div>

        <div v-if="categories.length === 0" class="empty-tip">
          <el-empty description="暂无分类" :image-size="100" />
        </div>
      </div>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="dialogVisible = false">
            完成
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Delete } from '@element-plus/icons-vue'

interface Category {
  id: number
  name: string
}

const dialogVisible = ref(false)
const newCategoryName = ref('')
const categories = ref<Category[]>([
  { id: 1, name: '电子产品' },
  { id: 2, name: '服装服饰' },
  { id: 3, name: '图书文献' },
  { id: 4, name: '艺术品' },
  { id: 5, name: '家居用品' },
  { id: 6, name: '其他' }
])

// 打开对话框
const open = () => {
  dialogVisible.value = true
}

// 添加分类
const addCategory = () => {
  if (!newCategoryName.value.trim()) {
    ElMessage.warning('请输入分类名称')
    return
  }

  const newId = categories.value.length > 0
    ? Math.max(...categories.value.map(c => c.id)) + 1
    : 1

  categories.value.push({
    id: newId,
    name: newCategoryName.value.trim()
  })

  ElMessage.success('分类添加成功')
  newCategoryName.value = ''
}

// 删除分类
const deleteCategory = async (id: number) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这个分类吗？',
      '警告',
      {
        app: undefined,
        components: undefined,
        config: undefined,
        directives: undefined,
        mixins: [],
        provides: undefined,
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    const index = categories.value.findIndex(c => c.id === id)
    if (index !== -1) {
      categories.value.splice(index, 1)
      ElMessage.success('分类删除成功')
    }
  } catch {
    // 用户取消删除
  }
}

// 对话框关闭处理
const handleClose = (done: () => void) => {
  ElMessageBox.confirm('确定要关闭吗？未保存的更改可能会丢失')
    .then(() => {
      done()
    })
    .catch(() => {
      // 取消关闭
    })
}

// 暴露方法给父组件
defineExpose({
  open
})
</script>

<style scoped>
.category-manager {
  .manager-content {
    padding: 10px 0;
  }

  .add-category {
    margin-bottom: 20px;
  }

  .category-input {
    width: 100%;
  }

  .category-list {
    max-height: 300px;
    overflow-y: auto;
  }

  .category-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 15px;
    margin-bottom: 8px;
    background: #f5f7fa;
    border-radius: 6px;
    transition: all 0.3s;

    &:hover {
      background: #ebeef5;
      transform: translateX(5px);
    }

    span {
      font-size: 14px;
      color: #606266;
    }

    .actions {
      display: flex;
      gap: 8px;
    }
  }

  .empty-tip {
    text-align: center;
    padding: 40px 0;
    color: #909399;
  }

  .dialog-footer {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
  }
}
</style>
EOF

echo "✅ CategoryManager.vue 已创建"