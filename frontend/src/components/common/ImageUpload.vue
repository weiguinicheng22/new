<template>
  <div class="image-upload">
    <el-upload
      class="avatar-uploader"
      :action="uploadAction"
      :headers="uploadHeaders"
      :show-file-list="false"
      :on-success="handleSuccess"
      :on-error="handleError"
      :before-upload="beforeUpload"
      accept="image/jpeg,image/png,image/gif,image/webp"
    >
      <div v-if="uploading" class="upload-loading">
        <el-icon class="is-loading"><Loading /></el-icon>
      </div>
      <img v-else-if="modelValue" :src="modelValue" class="preview-image" />
      <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
    </el-upload>
    <div v-if="modelValue" class="image-actions">
      <el-button size="small" type="danger" @click="$emit('update:modelValue', '')">移除</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { Loading } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const props = defineProps({
  modelValue: { type: String, default: '' }
})

const emit = defineEmits(['update:modelValue'])

const userStore = useUserStore()
const uploading = ref(false)

const uploadAction = '/api/upload/image'
const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${userStore.token}`
}))

function beforeUpload(file) {
  const isValidType = /^image\/(jpeg|png|gif|webp)$/.test(file.type)
  const isLt5M = file.size / 1024 / 1024 < 5
  if (!isValidType) {
    ElMessage.error('仅支持 JPG/PNG/GIF/WebP 格式')
    return false
  }
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过 5MB')
    return false
  }
  uploading.value = true
  return true
}

function handleSuccess(response) {
  uploading.value = false
  if (response.data && response.data.url) {
    emit('update:modelValue', response.data.url)
    ElMessage.success('头像上传成功')
  } else {
    ElMessage.error('上传失败，未获取到图片地址')
  }
}

function handleError() {
  uploading.value = false
  ElMessage.error('头像上传失败，请检查网络或文件格式')
}
</script>

<style scoped>
.avatar-uploader {
  width: 178px;
  height: 178px;
}
.preview-image {
  width: 178px;
  height: 178px;
  object-fit: cover;
  border-radius: 4px;
}
.avatar-uploader-icon {
  font-size: 28px;
  color: #8c939d;
  width: 178px;
  height: 178px;
  text-align: center;
  border: 1px dashed #d9d9d9;
  border-radius: 4px;
  line-height: 178px;
  cursor: pointer;
}
.upload-loading {
  width: 178px;
  height: 178px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px dashed #d9d9d9;
  border-radius: 4px;
  font-size: 32px;
  color: #409eff;
}
.image-actions {
  margin-top: 8px;
}
</style>
