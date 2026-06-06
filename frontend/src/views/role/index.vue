<template>
  <div class="page-container">
    <el-card class="table-card" shadow="never">
      <template #header>
        <div class="flex-between">
          <span>角色管理</span>
          <el-button type="primary" v-permission="'role:create'" @click="handleCreate">新增角色</el-button>
        </div>
      </template>

      <el-table :data="tableData" v-loading="loading" stripe style="width: 100%">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="roleName" label="角色名称" width="150" />
        <el-table-column prop="roleCode" label="角色编码" width="150" />
        <el-table-column prop="description" label="描述" min-width="200" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
              {{ row.status === 1 ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="创建时间" width="170" />
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <el-button size="small" v-permission="'role:update'" @click="handleEdit(row)">编辑</el-button>
            <el-button size="small" v-permission="'role:assign_perm'" @click="handleAssignPerm(row)">配置权限</el-button>
            <el-popconfirm v-if="row.roleCode !== 'super_admin'" title="确认删除?" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button size="small" type="danger" v-permission="'role:delete'">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <div style="margin-top: 16px; text-align: right">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <!-- Create/Edit Dialog -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑角色' : '新增角色'" width="500px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="角色名称" prop="roleName">
          <el-input v-model="form.roleName" placeholder="请输入角色名称" />
        </el-form-item>
        <el-form-item v-if="!isEdit" label="角色编码" prop="roleCode">
          <el-input v-model="form.roleCode" placeholder="如 editor" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" placeholder="角色描述" />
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

    <!-- Permission Assignment Dialog -->
    <el-dialog v-model="permDialogVisible" title="配置权限" width="450px">
      <el-tree
        ref="permTreeRef"
        :data="permTree"
        show-checkbox
        node-key="id"
        :props="{ label: 'permName' }"
        :default-checked-keys="checkedPermIds"
      />
      <template #footer>
        <el-button @click="permDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="savingPerm" @click="handleSavePerms">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { getRoleList, createRole, updateRole, deleteRole } from '@/api/role'
import { getPermissionTree, getPermissionsByRole } from '@/api/permission'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const saving = ref(false)
const savingPerm = ref(false)
const tableData = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref(null)
const formRef = ref(null)

const pagination = reactive({ page: 1, pageSize: 10, total: 0 })

const form = reactive({
  roleName: '', roleCode: '', description: '', status: 1
})

const rules = {
  roleName: [{ required: true, message: '请输入角色名称', trigger: 'blur' }],
  roleCode: [{ required: true, message: '请输入角色编码', trigger: 'blur' }]
}

// Permission dialog state
const permDialogVisible = ref(false)
const permTreeRef = ref(null)
const permTree = ref([])
const checkedPermIds = ref([])
const currentRoleId = ref(null)

async function fetchData() {
  loading.value = true
  try {
    const res = await getRoleList({ page: pagination.page, pageSize: pagination.pageSize })
    tableData.value = res.data.records
    pagination.total = res.data.total
  } finally { loading.value = false }
}

function handleCreate() {
  isEdit.value = false; editId.value = null
  Object.assign(form, { roleName: '', roleCode: '', description: '', status: 1 })
  dialogVisible.value = true
}

function handleEdit(row) {
  isEdit.value = true; editId.value = row.id
  Object.assign(form, { roleName: row.roleName, roleCode: row.roleCode, description: row.description || '', status: row.status })
  dialogVisible.value = true
}

async function handleSave() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  saving.value = true
  try {
    if (isEdit.value) {
      await updateRole(editId.value, { roleName: form.roleName, description: form.description, status: form.status })
      ElMessage.success('更新成功')
    } else {
      await createRole(form)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchData()
  } finally { saving.value = false }
}

async function handleDelete(id) {
  await deleteRole(id)
  ElMessage.success('删除成功')
  fetchData()
}

async function handleAssignPerm(row) {
  currentRoleId.value = row.id
  const [treeRes, permRes] = await Promise.all([getPermissionTree(), getPermissionsByRole(row.id)])
  permTree.value = treeRes.data
  checkedPermIds.value = (permRes.data || []).map(p => p.id)
  permDialogVisible.value = true
}

async function handleSavePerms() {
  savingPerm.value = true
  try {
    const checkedKeys = permTreeRef.value.getCheckedKeys()
    const halfCheckedKeys = permTreeRef.value.getHalfCheckedKeys()
    const allKeys = [...checkedKeys, ...halfCheckedKeys]
    await updateRole(currentRoleId.value, { permissionIds: allKeys })
    ElMessage.success('权限配置保存成功')
    permDialogVisible.value = false
  } finally { savingPerm.value = false }
}

fetchData()
</script>
