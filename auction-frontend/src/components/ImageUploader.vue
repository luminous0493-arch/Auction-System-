<template>
  <div class="image-uploader">
    <div class="upload-area" @click="triggerFileInput">
      <el-upload
        ref="uploadRef"
        :action="uploadUrl"
        :headers="headers"
        :multiple="true"
        :limit="maxCount"
        :file-list="fileList"
        :on-success="handleSuccess"
        :on-error="handleError"
        :on-exceed="handleExceed"
        :on-preview="handlePreview"
        :on-remove="handleRemove"
        :before-upload="beforeUpload"
        :accept="acceptTypes"
        list-type="picture-card"
        :auto-upload="false"
        :show-file-list="true"
        class="uploader"
      >
        <el-icon><Plus /></el-icon>
        <div class="upload-text">
          点击上传图片
          <div class="upload-hint">最多{{ maxCount }}张，每张不超过{{ maxSize }}MB</div>
        </div>
      </el-upload>
    </div>

    <!-- 图片预览模态框 -->
    <el-dialog v-model="dialogVisible" :title="previewTitle" width="800px">
      <img :src="previewImage" alt="预览" class="preview-image" />
    </el-dialog>

    <!-- 图片排序 -->
    <div v-if="sortedImages.length > 1" class="image-sortable">
      <div class="sort-title">拖动调整图片顺序（第一张将作为封面）</div>
      <draggable
        v-model="sortedImages"
        item-key="url"
        @end="handleSortEnd"
        class="sortable-list"
      >
        <template #item="{ element, index }">
          <div class="sortable-item">
            <div class="sortable-image">
              <el-image
                :src="element.url"
                fit="cover"
                class="sort-image"
              />
              <div class="sort-index">{{ index + 1 }}</div>
              <div class="sort-actions">
                <el-button
                  type="danger"
                  size="small"
                  circle
                  @click="removeImage(index)"
                >
                  <el-icon><Delete /></el-icon>
                </el-button>
              </div>
            </div>
          </div>
        </template>
      </draggable>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Delete } from '@element-plus/icons-vue'
import draggable from 'vuedraggable'
import type { UploadFile, UploadFiles, UploadUserFile } from 'element-plus'
import { useAuthStore } from '@/stores/auth'

interface ImageItem {
  url: string
  file?: File
  id?: string
  isNew?: boolean
}

const props = withDefaults(defineProps<{
  modelValue?: string[]
  maxCount?: number
  maxSize?: number
}>(), {
  modelValue: () => [],
  maxCount: 5,
  maxSize: 5
})

const emit = defineEmits<{
  'update:modelValue': [value: string[]]
  'change': [files: File[]]
}>()

const authStore = useAuthStore()
const uploadRef = ref()
const dialogVisible = ref(false)
const previewImage = ref('')
const previewTitle = ref('')
const fileList = ref<UploadUserFile[]>([])
const uploadedImages = ref<ImageItem[]>([])

// 计算属性
const sortedImages = computed({
  get: () => {
    if (props.modelValue.length === 0) return uploadedImages.value
    return props.modelValue.map(url => ({
      url,
      id: url,
      isNew: false
    })).concat(uploadedImages.value)
  },
  set: (value) => {
    emit('update:modelValue', value.map(img => img.url))
  }
})

// 上传配置
const uploadUrl = computed(() => `${import.meta.env.VITE_API_URL}/upload/image`)
const headers = computed(() => ({
  'Authorization': `Bearer ${authStore.token}`
}))
const acceptTypes = 'image/jpeg,image/png,image/webp,image/gif'

// 方法
const triggerFileInput = () => {
  // 通过编程方式触发文件选择
}

const beforeUpload = (file: File) => {
  // 检查文件大小
  const isLtMaxSize = file.size / 1024 / 1024 < props.maxSize
  if (!isLtMaxSize) {
    ElMessage.error(`图片大小不能超过 ${props.maxSize}MB!`)
    return false
  }

  // 检查文件类型
  const isImage = ['image/jpeg', 'image/png', 'image/webp', 'image/gif'].includes(file.type)
  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }

  // 检查数量限制
  if (sortedImages.value.length >= props.maxCount) {
    ElMessage.error(`最多只能上传 ${props.maxCount} 张图片`)
    return false
  }

  return true
}

const handleSuccess = (response: any, file: UploadFile) => {
  if (response.code === 200) {
    uploadedImages.value.push({
      url: response.data.url,
      id: response.data.id,
      isNew: true
    })
    emitChangeEvent()
    ElMessage.success('图片上传成功')
  } else {
    ElMessage.error(response.message || '上传失败')
  }
}

const handleError = (error: Error, file: UploadFile) => {
  console.error('上传错误:', error)
  ElMessage.error('图片上传失败，请重试')
}

const handleExceed = (files: File[]) => {
  ElMessage.warning(`最多只能上传 ${props.maxCount} 张图片`)
}

const handlePreview = (file: UploadFile) => {
  previewImage.value = file.url!
  previewTitle.value = file.name
  dialogVisible.value = true
}

const handleRemove = (file: UploadFile) => {
  const index = uploadedImages.value.findIndex(img => img.url === file.url)
  if (index > -1) {
    uploadedImages.value.splice(index, 1)
    emitChangeEvent()
  }
}

const removeImage = (index: number) => {
  ElMessageBox.confirm('确定要删除这张图片吗？', '提示', {
    app: undefined, components: undefined, config: undefined, directives: undefined, mixins: [], provides: undefined,
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    sortedImages.value.splice(index, 1)
    emitChangeEvent()
    ElMessage.success('删除成功')
  }).catch(() => {
    // 取消删除
  })
}

const handleSortEnd = () => {
  emitChangeEvent()
}

const emitChangeEvent = () => {
  const files: File[] = []
  sortedImages.value.forEach(img => {
    if (img.file) {
      files.push(img.file)
    }
  })
  emit('change', files)
}

// 手动上传
const submitUpload = () => {
  return new Promise((resolve, reject) => {
    if (uploadRef.value) {
      uploadRef.value.submit()
      resolve(true)
    } else {
      reject(new Error('上传组件未初始化'))
    }
  })
}

// 清空上传
const clearFiles = () => {
  if (uploadRef.value) {
    uploadRef.value.clearFiles()
  }
  uploadedImages.value = []
  fileList.value = []
}

defineExpose({
  submitUpload,
  clearFiles
})

// 监听外部值变化
watch(() => props.modelValue, (newVal) => {
  if (newVal.length === 0 && uploadedImages.value.length === 0) {
    fileList.value = []
  }
}, { deep: true })
</script>

<style scoped lang="scss">
.image-uploader {
  width: 100%;
}

.upload-area {
  :deep(.el-upload) {
    width: 100%;
    height: 200px;
    border: 2px dashed var(--el-border-color);
    border-radius: var(--border-radius-lg);
    background: var(--el-color-white);
    transition: all var(--transition-base);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    cursor: pointer;

    &:hover {
      border-color: var(--color-primary);
      background: var(--el-color-primary-light-9);
    }
  }

  :deep(.el-upload-list) {
    margin-top: 20px;
  }
}

.upload-text {
  margin-top: 10px;
  text-align: center;
  color: var(--el-text-color-secondary);
}

.upload-hint {
  font-size: var(--font-size-xs);
  color: var(--el-text-color-placeholder);
  margin-top: 4px;
}

.preview-image {
  width: 100%;
  max-height: 600px;
  object-fit: contain;
}

.image-sortable {
  margin-top: var(--spacing-xl);
}

.sort-title {
  font-size: var(--font-size-sm);
  color: var(--el-text-color-secondary);
  margin-bottom: var(--spacing-md);
}

.sortable-list {
  display: flex;
  flex-wrap: wrap;
  gap: var(--spacing-md);
}

.sortable-item {
  position: relative;
}

.sortable-image {
  position: relative;
  width: 100px;
  height: 100px;
  border-radius: var(--border-radius-md);
  overflow: hidden;
  border: 2px solid var(--el-border-color);
  cursor: move;

  &:hover {
    border-color: var(--color-primary);

    .sort-actions {
      opacity: 1;
    }
  }
}

.sort-image {
  width: 100%;
  height: 100%;
}

.sort-index {
  position: absolute;
  top: 4px;
  left: 4px;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: var(--font-size-xs);
  font-weight: bold;
}

.sort-actions {
  position: absolute;
  bottom: 4px;
  right: 4px;
  opacity: 0;
  transition: opacity var(--transition-base);
}
</style>