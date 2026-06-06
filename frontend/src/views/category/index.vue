<template>
  <div class="page-container">
    <el-card class="table-card" shadow="never">
      <template #header>
        <div class="flex-between">
          <span>分类管理</span>
          <el-button type="primary" v-permission="'category:create'" @click="handleCreate">新增分类</el-button>
        </div>
      </template>

      <el-table :data="tableData" v-loading="loading" row-key="id" stripe style="width: 100%">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="name" label="分类名称" min-width="180">
          <template #default="{ row }">
            <el-link type="primary" @click="$router.push(`/news?categoryId=${row.id}`)">{{ row.name }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="200" />
        <el-table-column prop="newsCount" label="新闻总数" width="100" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
              {{ row.status === 1 ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="创建时间" width="170" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" v-permission="'category:update'" @click="handleEdit(row)">编辑</el-button>
            <el-popconfirm title="确认删除?" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button size="small" type="danger" v-permission="'category:delete'">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="分类名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入分类名称" />
        </el-form-item>
        <el-form-item label="父分类">
          <el-tree-select v-model="form.parentId" :data="parentTree" placeholder="无(顶级分类)"
            check-strictly :props="{ label: 'name', value: 'id' }" clearable />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" placeholder="分类描述" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.status" :active-value="1" :inactive-value="0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { getCategoryList, getAllCategories, createCategory, updateCategory, deleteCategory } from '@/api/category'
import { getNewsList } from '@/api/news'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const saving = ref(false)
const tableData = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const parentTree = ref([])

const form = reactive({
  name: '', description: '', parentId: null, status: 1
})

const rules = {
  name: [{ required: true, message: '请输入分类名称', trigger: 'blur' }]
}

const dialogTitle = computed(() => isEdit.value ? '编辑分类' : '新增分类')

async function fetchData() {
  loading.value = true
  try {
    const res = await getCategoryList({ page: 1, pageSize: 1000 })
    const records = res.data.records

    const counts = await Promise.all(
      records.map(cat =>
        getNewsList({ categoryId: cat.id, pageSize: 1 })
          .then(r => r.data?.total ?? 0)
          .catch(() => 0)
      )
    )

    tableData.value = records.map((row, i) => ({
      ...row,
      newsCount: counts[i]
    }))
    parentTree.value = [{ id: 0, name: '顶级分类', children: records }]
  } finally {
    loading.value = false
  }
}

function handleCreate() {
  isEdit.value = false
  editId.value = null
  Object.assign(form, { name: '', description: '', parentId: null, status: 1 })
  dialogVisible.value = true
}

function handleEdit(row) {
  isEdit.value = true
  editId.value = row.id
  Object.assign(form, {
    name: row.name, description: row.description || '',
    parentId: row.parentId || null, status: row.status
  })
  dialogVisible.value = true
}

async function handleSave() {
  saving.value = true
  try {
    if (isEdit.value) {
      await updateCategory(editId.value, form)
      ElMessage.success('更新成功')
    } else {
      await createCategory(form)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchData()
  } finally {
    saving.value = false
  }
}

async function handleDelete(id) {
  await deleteCategory(id)
  ElMessage.success('删除成功')
  fetchData()
}

fetchData()
</script>
