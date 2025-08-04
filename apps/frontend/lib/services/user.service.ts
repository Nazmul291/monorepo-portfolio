import { apiClient } from '../api';
import type { User } from '../types';

export class UserService {
  async getUsers(): Promise<{ users: User[] }> {
    return apiClient.get('/api/users');
  }

  async createUser(user: Omit<User, 'id'>): Promise<{ message: string; user: User }> {
    return apiClient.post('/api/users', user);
  }

  async healthCheck(): Promise<{ status: string; service: string }> {
    return apiClient.get('/api/health');
  }

  async hello(name?: string): Promise<{ message: string }> {
    return apiClient.get('/api/hello', name ? { name } : undefined);
  }
}

export const userService = new UserService();