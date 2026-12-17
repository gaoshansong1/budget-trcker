<template>
  <div>
    <h1>我的记账本</h1>

  <div>
  <p>总收入：{{ totalIncome.toFixed(2) }} 元</p>
  <p>总支出：{{ totalExpense.toFixed(2) }} 元</p>
  <p>结余：{{ balance.toFixed(2) }} 元</p>
  </div>

    <!-- ← 新增：1 个输入框 + 1 个按钮 -->

    <input v-model="newTitle" placeholder="名称（如：奶茶）" />
    <input v-model="newAmount" type="number" placeholder="金额"/>

    <select v-model="newType">
      <option value="expense">支出</option>
      <option value="income">收入</option>
    </select>

    <input v-model="newCategory" placeholder="分类（如：餐饮）" />
    <button @click="add">记一笔</button>

    <ul>
      <li v-for="item in records" :key="item.id">
        [{{ item.category }}] {{ item.title }}：
        {{ item.type === 'income' ? '+' : '-' }}{{ item.amount }} 元
      </li>
    </ul>
  </div>
</template>

<script setup>
import { ref,computed,onMounted } from 'vue'
import axios from 'axios'

// 先用 3 条假数据练前端语法，第 4 关再换成从后端拿
const records = ref([])

// ← 新增：存输入框里的文字，一开始是空字符串
const newTitle = ref('')
const newAmount = ref('')
const newType = ref('expense') 
const newCategory = ref('餐饮') 

// ← 新增：点按钮时运行的函数
async function add() {
    // 如果没填名称，或者没填金额，就弹窗提醒并结束
  if (!newTitle.value || !newAmount.value) {
    alert('请先填写名称和金额')
    return
  }
  records.value.push({
    id: records.value.length + 1,
    title: newTitle.value,
    amount: Number(newAmount.value),  // 转成数字，类似 Python 的 float()
    type: newType.value,
    category: newCategory.value
  })
  newTitle.value = ''  // 添加完把输入框清空
  newAmount.value= ''


  await loadRecords()//保存完后，重新向后端要一次最新列表
}

// 自动计算总收入（records 一变，这里自动重算）
const totalIncome = computed(() => {
  let sum = 0
  for (const item of records.value) {
    if (item.type === 'income') {
      sum += item.amount
    }
  }
  return sum
})

// 自动计算总支出
const totalExpense = computed(() => {
  let sum = 0
  for (const item of records.value) {
    if (item.type === 'expense') {
      sum += item.amount
    }
  }
  return sum
})

// 自动计算结余（收入 - 支出）
const balance = computed(() => totalIncome.value - totalExpense.value)

// 向后端 GET /records 要所有账单
async function loadRecords() {
  const res = await axios.get('http://127.0.0.1:8000/records')
  records.value = res.data   // 后端返回的列表就在 res.data 里
}

// 网页刚打开时，自动执行一次 loadRecords
onMounted(() => {
  loadRecords()
})

</script>