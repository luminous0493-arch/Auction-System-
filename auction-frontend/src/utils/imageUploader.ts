// src/utils/imageUploader.ts
export const uploadImage = async (file: File): Promise<string> => {
  try {
    // 创建FormData
    const formData = new FormData()
    formData.append('image', file)

    // 调用图片上传API
    const response = await fetch('/api/upload', {
      method: 'POST',
      body: formData
    })

    if (!response.ok) {
      throw new Error('图片上传失败')
    }

    const result = await response.json()
    return result.url // 返回图片URL
  } catch (error) {
    console.error('图片上传失败:', error)
    throw error
  }
}

// 批量上传图片
export const uploadImages = async (files: File[]): Promise<string[]> => {
  const uploadPromises = files.map(file => uploadImage(file))
  return Promise.all(uploadPromises)
}