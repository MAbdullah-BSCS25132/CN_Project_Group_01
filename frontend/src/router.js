
import HistoryView from './views/HistoryView.vue'
import DescribeView from './views/DescribeView.vue'
import { createRouter, createWebHistory } from 'vue-router'
import { auth, loadUser } from './auth'

import Home from './views/Home.vue'
import Login from './views/Login.vue'
import Register from './views/Register.vue'
import ChangePassword from './views/ChangePassword.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: Home,
    },
    {
      path: '/login',
      name: 'login',
      component: Login,
    },
    {
      path: '/register',
      name: 'register',
      component: Register,
    },
    {
      path: '/password',
      name: 'password',
      component: ChangePassword,
      meta: { requiresAuth: true },
    },
    {
      path: '/describe',
      component: DescribeView,
      meta: { requiresAuth: true },
    },
    {
      path: '/history',
      component: HistoryView,
      meta: { requiresAuth: true },
    },
    {
      path: '/records',
      redirect: '/history',
    },
  ],
})

router.beforeEach(async (to) => {
  if (!auth.loaded) {
    await loadUser()
  }

  if (to.meta.requiresAuth && !auth.user) {
    return { name: 'login' }
  }

  if (to.name === 'login' && auth.user) {
    return { name: 'home' }
  }
})

export default router
