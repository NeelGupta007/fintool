import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  Alert,
  TextInput,
  ActivityIndicator,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../../contexts/AuthContext';
import { useRouter } from 'expo-router';
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import * as SMS from 'expo-sms';

const EXPO_PUBLIC_BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

interface Category {
  id: string;
  name: string;
  icon: string;
  type: string;
}

export default function Profile() {
  const { logout } = useAuth();
  const router = useRouter();
  const [categories, setCategories] = useState<Category[]>([]);
  const [newCategoryName, setNewCategoryName] = useState('');
  const [loading, setLoading] = useState(false);
  const [hasSMSPermission, setHasSMSPermission] = useState(false);

  useEffect(() => {
    fetchCategories();
    checkSMSPermission();
  }, []);

  const fetchCategories = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await axios.get(`${EXPO_PUBLIC_BACKEND_URL}/api/categories`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      setCategories(response.data);
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  };

  const checkSMSPermission = async () => {
    const { status } = await SMS.getPermissionsAsync();
    setHasSMSPermission(status === 'granted');
  };

  const requestSMSPermission = async () => {
    const { status } = await SMS.requestPermissionsAsync();
    setHasSMSPermission(status === 'granted');
    if (status === 'granted') {
      Alert.alert('Success', 'SMS permission granted');
    } else {
      Alert.alert('Permission Denied', 'SMS permission is required for automatic expense detection');
    }
  };

  const addCategory = async () => {
    if (!newCategoryName.trim()) {
      Alert.alert('Error', 'Please enter a category name');
      return;
    }

    setLoading(true);
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await axios.post(
        `${EXPO_PUBLIC_BACKEND_URL}/api/categories`,
        {
          name: newCategoryName,
          icon: 'help-circle',
        },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );
      setCategories([...categories, response.data]);
      setNewCategoryName('');
      Alert.alert('Success', 'Category added');
    } catch (error) {
      console.error('Error adding category:', error);
      Alert.alert('Error', 'Failed to add category');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = async () => {
    Alert.alert('Logout', 'Are you sure you want to logout?', [
      { text: 'Cancel', style: 'cancel' },
      {
        text: 'Logout',
        style: 'destructive',
        onPress: async () => {
          await logout();
          router.replace('/auth/login');
        },
      },
    ]);
  };

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Profile & Settings</Text>
      </View>

      <View style={styles.content}>
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>SMS Permissions</Text>
          <View style={styles.permissionCard}>
            <View style={styles.permissionInfo}>
              <Ionicons
                name={hasSMSPermission ? 'checkmark-circle' : 'alert-circle'}
                size={24}
                color={hasSMSPermission ? '#10b981' : '#f59e0b'}
              />
              <View style={styles.permissionText}>
                <Text style={styles.permissionTitle}>
                  SMS Reading {hasSMSPermission ? 'Enabled' : 'Disabled'}
                </Text>
                <Text style={styles.permissionSubtitle}>
                  {hasSMSPermission
                    ? 'Automatic expense detection is active'
                    : 'Enable to auto-detect expenses from SMS'}
                </Text>
              </View>
            </View>
            {!hasSMSPermission && (
              <TouchableOpacity style={styles.enableButton} onPress={requestSMSPermission}>
                <Text style={styles.enableButtonText}>Enable</Text>
              </TouchableOpacity>
            )}
          </View>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Manage Categories</Text>
          <View style={styles.addCategoryCard}>
            <TextInput
              style={styles.categoryInput}
              placeholder="New category name"
              value={newCategoryName}
              onChangeText={setNewCategoryName}
              placeholderTextColor="#9ca3af"
            />
            <TouchableOpacity
              style={styles.addButton}
              onPress={addCategory}
              disabled={loading}
            >
              {loading ? (
                <ActivityIndicator color="#fff" size="small" />
              ) : (
                <Ionicons name="add" size={24} color="#fff" />
              )}
            </TouchableOpacity>
          </View>

          <View style={styles.categoriesList}>
            {categories.map((cat) => (
              <View key={cat.id} style={styles.categoryItem}>
                <View style={styles.categoryItemLeft}>
                  <Ionicons name="pricetag" size={20} color="#6366f1" />
                  <Text style={styles.categoryItemName}>{cat.name}</Text>
                </View>
                <Text
                  style={[
                    styles.categoryItemType,
                    cat.type === 'custom' && styles.categoryItemTypeCustom,
                  ]}
                >
                  {cat.type}
                </Text>
              </View>
            ))}
          </View>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>App Info</Text>
          <View style={styles.infoCard}>
            <Text style={styles.infoText}>Version 1.0.0</Text>
            <Text style={styles.infoSubtext}>FinTool - Smart Expense Tracker</Text>
            <Text style={styles.infoSubtext}>AI-powered expense management</Text>
          </View>
        </View>

        <TouchableOpacity style={styles.logoutButton} onPress={handleLogout}>
          <Ionicons name="log-out" size={20} color="#ef4444" />
          <Text style={styles.logoutButtonText}>Logout</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f9fafb',
  },
  header: {
    backgroundColor: '#6366f1',
    paddingTop: 48,
    paddingHorizontal: 20,
    paddingBottom: 24,
    borderBottomLeftRadius: 24,
    borderBottomRightRadius: 24,
  },
  headerTitle: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
  },
  content: {
    padding: 16,
  },
  section: {
    backgroundColor: '#fff',
    padding: 20,
    borderRadius: 16,
    marginBottom: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 8,
    elevation: 2,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#1f2937',
    marginBottom: 16,
  },
  permissionCard: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  permissionInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  permissionText: {
    marginLeft: 12,
    flex: 1,
  },
  permissionTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1f2937',
    marginBottom: 4,
  },
  permissionSubtitle: {
    fontSize: 13,
    color: '#6b7280',
  },
  enableButton: {
    backgroundColor: '#6366f1',
    paddingHorizontal: 20,
    paddingVertical: 10,
    borderRadius: 8,
  },
  enableButtonText: {
    color: '#fff',
    fontSize: 14,
    fontWeight: '600',
  },
  addCategoryCard: {
    flexDirection: 'row',
    gap: 12,
  },
  categoryInput: {
    flex: 1,
    borderWidth: 1,
    borderColor: '#e5e7eb',
    borderRadius: 12,
    paddingHorizontal: 16,
    height: 48,
    fontSize: 16,
    color: '#1f2937',
    backgroundColor: '#f9fafb',
  },
  addButton: {
    width: 48,
    height: 48,
    backgroundColor: '#6366f1',
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
  },
  categoriesList: {
    marginTop: 16,
    gap: 8,
  },
  categoryItem: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: 12,
    backgroundColor: '#f9fafb',
    borderRadius: 8,
  },
  categoryItemLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  categoryItemName: {
    fontSize: 15,
    color: '#1f2937',
    fontWeight: '500',
  },
  categoryItemType: {
    fontSize: 12,
    color: '#9ca3af',
    textTransform: 'uppercase',
  },
  categoryItemTypeCustom: {
    color: '#6366f1',
  },
  infoCard: {
    gap: 8,
  },
  infoText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1f2937',
  },
  infoSubtext: {
    fontSize: 14,
    color: '#6b7280',
  },
  logoutButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 16,
    borderRadius: 12,
    borderWidth: 2,
    borderColor: '#fecaca',
    backgroundColor: '#fff',
    marginBottom: 32,
    gap: 12,
  },
  logoutButtonText: {
    color: '#ef4444',
    fontSize: 16,
    fontWeight: '600',
  },
});