<template>
  <div class="page-container">
    <el-card v-if="news" shadow="never">
      <template #header>
        <div class="flex-between">
          <span>新闻详情</span>
          <div>
            <el-button v-if="news.status === 'pending'" type="success" v-permission="'news:approve'" @click="handleApprove">审核通过</el-button>
            <el-button v-if="news.status === 'pending'" type="danger" v-permission="'news:approve'" @click="handleReject">驳回</el-button>
            <el-button v-if="news.status === 'approved'" type="primary" v-permission="'news:publish'" @click="handlePublish">发布</el-button>
            <el-popconfirm v-if="news.status === 'published'" title="确认下架?" @confirm="handleUnpublish">
              <template #reference>
                <el-button type="warning" v-permission="'news:publish'">下架</el-button>
              </template>
            </el-popconfirm>
            <el-button @click="$router.push('/news')">返回</el-button>
          </div>
        </div>
      </template>

      <h1 class="news-title">{{ news.title }}</h1>
      <div class="news-meta">
        <span>作者: {{ news.authorName }}</span>
        <span>分类: {{ news.categoryName }}</span>
        <span>状态: <el-tag :type="statusType(news.status)">{{ statusLabel(news.status) }}</el-tag></span>
        <span>浏览量: {{ news.viewCount }}</span>
        <span>创建时间: {{ news.createTime }}</span>
        <span v-if="news.publishTime">发布时间: {{ news.publishTime }}</span>
      </div>
      <div class="news-content" v-html="news.content"></div>
    </el-card>

    <!-- 评论区 -->
    <el-card v-if="news" shadow="never" style="margin-top: 16px">
      <template #header><span>评论 ({{ commentTotal }})</span></template>

      <div class="comment-form">
        <el-input
          v-model="commentText"
          type="textarea"
          :rows="3"
          placeholder="说点什么吧..."
          maxlength="500"
          show-word-limit
        />
        <el-button type="primary" style="margin-top: 10px" :loading="commentSubmitting" @click="handleSubmitComment">
          发表评论
        </el-button>
      </div>

      <el-divider />

      <div v-if="comments.length === 0" class="empty-comments">暂无评论，快来发表第一条评论吧</div>
      <div v-for="item in comments" :key="item.id" class="comment-item">
        <div class="comment-header">
          <span class="comment-author">{{ item.username }}</span>
          <span class="comment-time">{{ item.createTime }}</span>
        </div>
        <div class="comment-body">{{ item.content }}</div>
      </div>

      <div v-if="commentTotal > comments.length" style="text-align: center; margin-top: 16px">
        <el-button text @click="loadComments">加载更多</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getNewsById, approveNews, rejectNews, publishNews, unpublishNews } from '@/api/news'
import { getCommentList, createComment } from '@/api/comment'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const news = ref(null)

const statusMap = {
  draft: '草稿', pending: '待审核', approved: '已通过', rejected: '已驳回', published: '已发布'
}

// 评论相关
const comments = ref([])
const commentTotal = ref(0)
const commentPage = ref(1)
const commentText = ref('')
const commentSubmitting = ref(false)

function statusLabel(s) { return statusMap[s] || s }
function statusType(s) {
  const map = { draft: 'info', pending: 'warning', approved: 'success', rejected: 'danger', published: '' }
  return map[s] || 'info'
}

async function handleApprove() {
  await approveNews(news.value.id, {})
  ElMessage.success('审核通过')
  fetchNews()
}

async function handleReject() {
  const { value } = await ElMessageBox.prompt('请输入驳回原因', '驳回', {
    confirmButtonText: '确定', cancelButtonText: '取消'
  })
  await rejectNews(news.value.id, { rejectReason: value })
  ElMessage.success('已驳回')
  fetchNews()
}

async function handlePublish() {
  await publishNews(news.value.id)
  ElMessage.success('已发布')
  fetchNews()
}

async function handleUnpublish() {
  await unpublishNews(news.value.id)
  ElMessage.success('已下架')
  fetchNews()
}

async function fetchNews() {
  const res = await getNewsById(route.params.id)
  news.value = res.data
}

async function loadComments() {
  try {
    const res = await getCommentList({
      newsId: Number(route.params.id),
      page: commentPage.value,
      pageSize: 10
    })
    if (res.data) {
      comments.value = [...comments.value, ...res.data.records]
      commentTotal.value = res.data.total
      commentPage.value++
    }
  } catch { /* 评论加载失败不阻塞新闻详情 */ }
}

async function handleSubmitComment() {
  const text = commentText.value.trim()
  if (!text) {
    ElMessage.warning('请输入评论内容')
    return
  }
  commentSubmitting.value = true
  try {
    await createComment({ newsId: Number(route.params.id), content: text })
    ElMessage.success('评论成功')
    commentText.value = ''
    commentPage.value = 1
    comments.value = []
    await loadComments()
  } catch (e) {
    ElMessage.error(e.response?.data?.message || '评论失败')
  } finally {
    commentSubmitting.value = false
  }
}

onMounted(() => {
  fetchNews()
  loadComments()
})
</script>

<style lang="scss" scoped>
.news-title {
  font-size: 24px;
  margin-bottom: 16px;
}
.news-meta {
  display: flex;
  gap: 24px;
  flex-wrap: wrap;
  color: #909399;
  font-size: 13px;
  padding-bottom: 16px;
  border-bottom: 1px solid #ebeef5;
  margin-bottom: 20px;
}
.news-content {
  line-height: 1.8;
}
.comment-form {
  margin-bottom: 8px;
}
.empty-comments {
  text-align: center;
  color: #909399;
  padding: 32px 0;
  font-size: 14px;
}
.comment-item {
  padding: 12px 0;
  border-bottom: 1px solid #f0f0f0;
  &:last-child { border-bottom: none; }
}
.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}
.comment-author {
  font-weight: 600;
  color: #303133;
}
.comment-time {
  font-size: 12px;
  color: #c0c4cc;
}
.comment-body {
  color: #606266;
  line-height: 1.6;
}
</style>
