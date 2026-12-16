<template>
  <div>
    <h1>我的记账本</h1>

    <!-- 1. 顶部收支汇总（自动计算，保留 2 位小数） -->
    <div>
      <p>总收入：{{ totalIncome.toFixed(2) }} 元</p>
      <p>总支出：{{ totalExpense.toFixed(2) }} 元</p>
      <p>结余：{{ balance.toFixed(2) }} 元</p>
    </div>

    <hr />

    <!-- 2. 记一笔表单 -->
    <div>
      <input v-model.trim="form.title" placeholder="名称（如：奶茶）" />
      <input v-model.number="form.amount" type="number" placeholder="金额" />

      <select v-model="form.type">
        <option value="expense">支出</option>
        <option value="income">收入</option>
      </select>

      <input v-model.trim="form.category" placeholder="分类（如：餐饮）" />

      <button @click="addRecord">记一笔</button>
    </div>

    <hr />

    <!-- 3. 账单列表 -->
    <ul>
      <li v-for="item in records" :key="item.id">
        [{{ item.category }}] {{ item.title }}：
        {{ item.type === 'income' ? '+' : '-' }}{{ item.amount }} 元
      </li>
    </ul>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'

// 账单列表（还是先用假数据）
const records = ref([
  { id: 1, title: '午饭', amount: 25.5, type: 'expense', category: '餐饮' },
  { id: 2, title: '工资', amount: 8000, type: 'income', category: '工资' },
  { id: 3, title: '电影票', amount: 50, type: 'expense', category: '娱乐' },
])

// 表单数据：用 reactive 包一个对象，读写不用加 .value
const form = reactive({
  title: '',
  amount: '',
  type: 'expense',
  category: '餐饮',
})

// 自动计算总收入（records 一变，这里自动重算！）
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

// 自动计算结余
const balance = computed(() => totalIncome.value - totalExpense.value)

// 点击“记一笔”按钮时执行
function addRecord() {
  // 没填名称或金额大于 0 才允许添加
  if (!form.title || !form.amount || form.amount <= 0) {
    alert('请填写名称和大于 0 的金额')
    return
  }

  // 往列表末尾加一条新账单（注意 ref 要用 .value）
  records.value.push({
    id: records.value.length + 1,
    title: form.title,
    amount: Number(form.amount),
    type: form.type,
    category: form.category || '其他',
  })

  // 添加完清空名称和金额，方便记下一笔
  form.title = ''
  form.amount = ''
}
</script>