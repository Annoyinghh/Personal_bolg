import { defineStore } from 'pinia'
import api from '@/api'

export const usePostStore = defineStore('post', {
  state: () => ({
    posts: [],
    currentPost: null,
    loading: false,
    error: null
  }),

  actions: {
    async getPosts(page = 0, size = 10, sort = 'createdAt,desc') {
      this.loading = true
      this.error = null
      try {
        const response = await api.get('/api/articles', {
          params: { page, size, sort }
        })
        this.posts = response.data.content
        return response.data
      } catch (error) {
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    },

    async getPost(id) {
      this.loading = true
      this.error = null
      try {
        const response = await api.get(`/api/articles/${id}`)
        this.currentPost = response.data
        return response.data
      } catch (error) {
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    },

    async createPost(postData) {
      this.loading = true
      this.error = null
      try {
        const response = await api.post('/api/articles', postData)
        this.posts.unshift(response.data)
        return response.data
      } catch (error) {
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    },

    async updatePost(id, postData) {
      this.loading = true
      this.error = null
      try {
        const response = await api.put(`/api/articles/${id}`, postData)
        const index = this.posts.findIndex(post => post.id === id)
        if (index !== -1) {
          this.posts[index] = response.data
        }
        if (this.currentPost?.id === id) {
          this.currentPost = response.data
        }
        return response.data
      } catch (error) {
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    },

    async deletePost(id) {
      this.loading = true
      this.error = null
      try {
        await api.delete(`/api/articles/${id}`)
        this.posts = this.posts.filter(post => post.id !== id)
        if (this.currentPost?.id === id) {
          this.currentPost = null
        }
        return true
      } catch (error) {
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    },

    async getUserPosts() {
      this.loading = true
      this.error = null
      try {
        const response = await api.get('/api/articles/my')
        return response.data
      } catch (error) {
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    },

    async getPopularPosts() {
      this.loading = true
      this.error = null
      try {
        const response = await api.get('/api/articles/top')
        return response.data
      } catch (error) {
        this.error = error.message
        throw error
      } finally {
        this.loading = false
      }
    }
  }
}) 