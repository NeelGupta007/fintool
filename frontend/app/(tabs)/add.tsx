import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TextInput,
  TouchableOpacity,
  ScrollView,
  KeyboardAvoidingView,
  Platform,
  Alert,
  ActivityIndicator,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import * as DocumentPicker from 'expo-document-picker';
import * as ImagePicker from 'expo-image-picker';
import * as SMS from 'expo-sms';
import { useRouter } from 'expo-router';

const EXPO_PUBLIC_BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

interface Category {
  id: string;
  name: string;
  icon: string;
}

export default function AddExpense() {
  const [amount, setAmount] = useState('');
  const [description, setDescription] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');
  const [date, setDate] = useState(new Date().toISOString().split('T')[0]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(false);
  const [aiPredicting, setAiPredicting] = useState(false);
  const router = useRouter();

  useEffect(() => {
    fetchCategories();
    requestSMSPermission();
  }, []);

  const fetchCategories = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await axios.get(`${EXPO_PUBLIC_BACKEND_URL}/api/categories`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      setCategories(response.data);
      if (response.data.length > 0) {
        setSelectedCategory(response.data[0].name);
      }
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  };

  const requestSMSPermission = async () => {
    const { status } = await SMS.requestPermissionsAsync();
    if (status !== 'granted') {
      console.log('SMS permission not granted');
    }
  };

  const predictCategory = async () => {
    if (!description.trim()) {
      Alert.alert('Error', 'Please enter a description first');
      return;
    }

    setAiPredicting(true);
    try {
      const token = await AsyncStorage.getItem('token');
      const formData = new FormData();
      formData.append('description', description);

      const response = await axios.post(
        `${EXPO_PUBLIC_BACKEND_URL}/api/ai/categorize`,
        formData,
        {
          headers: {
            Authorization: `Bearer ${token}`,
            'Content-Type': 'multipart/form-data',
          },
        }
      );
      setSelectedCategory(response.data.category);
      Alert.alert('Success', `AI predicted: ${response.data.category}`);
    } catch (error) {
      console.error('Error predicting category:', error);
      Alert.alert('Error', 'Failed to predict category');
    } finally {
      setAiPredicting(false);
    }
  };

  const addExpense = async () => {
    if (!amount || !description || !selectedCategory) {
      Alert.alert('Error', 'Please fill all fields');
      return;
    }

    setLoading(true);
    try {
      const token = await AsyncStorage.getItem('token');
      await axios.post(
        `${EXPO_PUBLIC_BACKEND_URL}/api/expenses`,
        {
          amount: parseFloat(amount),
          description,
          category: selectedCategory,
          date,
          payment_method: 'Manual',
        },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );
      Alert.alert('Success', 'Expense added successfully');
      setAmount('');
      setDescription('');
      setDate(new Date().toISOString().split('T')[0]);
    } catch (error) {
      console.error('Error adding expense:', error);
      Alert.alert('Error', 'Failed to add expense');
    } finally {
      setLoading(false);
    }
  };

  const uploadStatement = async () => {
    try {
      const result = await DocumentPicker.getDocumentAsync({
        type: ['application/pdf', 'text/csv', 'image/*'],
      });

      if (!result.canceled && result.assets[0]) {
        setLoading(true);
        const file = result.assets[0];
        const token = await AsyncStorage.getItem('token');

        const formData = new FormData();
        formData.append('file', {
          uri: file.uri,
          name: file.name,
          type: file.mimeType || 'application/octet-stream',
        } as any);

        const response = await axios.post(
          `${EXPO_PUBLIC_BACKEND_URL}/api/statement/upload`,
          formData,
          {
            headers: {
              Authorization: `Bearer ${token}`,
              'Content-Type': 'multipart/form-data',
            },
          }
        );

        Alert.alert('Success', response.data.message);
      }
    } catch (error: any) {
      console.error('Error uploading statement:', error);
      Alert.alert('Error', 'Failed to upload statement');
    } finally {
      setLoading(false);
    }
  };

  const uploadImage = async () => {
    try {
      const result = await ImagePicker.launchImageLibraryAsync({
        mediaTypes: ImagePicker.MediaTypeOptions.Images,
        quality: 1,
      });

      if (!result.canceled && result.assets[0]) {
        setLoading(true);
        const token = await AsyncStorage.getItem('token');

        const formData = new FormData();
        formData.append('file', {
          uri: result.assets[0].uri,
          name: 'statement.jpg',
          type: 'image/jpeg',
        } as any);

        const response = await axios.post(
          `${EXPO_PUBLIC_BACKEND_URL}/api/statement/upload`,
          formData,
          {
            headers: {
              Authorization: `Bearer ${token}`,
              'Content-Type': 'multipart/form-data',
            },
          }
        );

        Alert.alert('Success', response.data.message);
      }
    } catch (error) {
      console.error('Error uploading image:', error);
      Alert.alert('Error', 'Failed to process image');
    } finally {
      setLoading(false);
    }
  };

  return (
    <KeyboardAvoidingView
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
      style={styles.container}
    >
      <ScrollView contentContainerStyle={styles.scrollContent}>
        <View style={styles.header}>
          <Text style={styles.headerTitle}>Add Expense</Text>
        </View>

        <View style={styles.form}>
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Manual Entry</Text>

            <View style={styles.inputContainer}>
              <Ionicons name="cash" size={20} color="#6b7280" />
              <TextInput
                style={styles.input}
                placeholder="Amount"
                value={amount}
                onChangeText={setAmount}
                keyboardType="decimal-pad"
                placeholderTextColor="#9ca3af"
              />
            </View>

            <View style={styles.inputContainer}>
              <Ionicons name="document-text" size={20} color="#6b7280" />
              <TextInput
                style={styles.input}
                placeholder="Description"
                value={description}
                onChangeText={setDescription}
                placeholderTextColor="#9ca3af"
              />
            </View>

            <TouchableOpacity
              style={styles.aiButton}
              onPress={predictCategory}
              disabled={aiPredicting}
            >
              {aiPredicting ? (
                <ActivityIndicator color="#6366f1" />
              ) : (
                <>
                  <Ionicons name="sparkles" size={20} color="#6366f1" />
                  <Text style={styles.aiButtonText}>AI Predict Category</Text>
                </>
              )}
            </TouchableOpacity>

            <View style={styles.categoryContainer}>
              <Text style={styles.label}>Category</Text>
              <ScrollView horizontal showsHorizontalScrollIndicator={false}>
                {categories.map((cat) => (
                  <TouchableOpacity
                    key={cat.id}
                    style={[
                      styles.categoryChip,
                      selectedCategory === cat.name && styles.categoryChipSelected,
                    ]}
                    onPress={() => setSelectedCategory(cat.name)}
                  >
                    <Text
                      style={[
                        styles.categoryText,
                        selectedCategory === cat.name && styles.categoryTextSelected,
                      ]}
                    >
                      {cat.name}
                    </Text>
                  </TouchableOpacity>
                ))}
              </ScrollView>
            </View>

            <View style={styles.inputContainer}>
              <Ionicons name="calendar" size={20} color="#6b7280" />
              <TextInput
                style={styles.input}
                placeholder="Date (YYYY-MM-DD)"
                value={date}
                onChangeText={setDate}
                placeholderTextColor="#9ca3af"
              />
            </View>

            <TouchableOpacity
              style={styles.submitButton}
              onPress={addExpense}
              disabled={loading}
            >
              {loading ? (
                <ActivityIndicator color="#fff" />
              ) : (
                <Text style={styles.submitButtonText}>Add Expense</Text>
              )}
            </TouchableOpacity>
          </View>

          <View style={styles.divider} />

          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Upload Statement</Text>
            <Text style={styles.sectionSubtitle}>
              AI will extract all expenses automatically
            </Text>

            <TouchableOpacity style={styles.uploadButton} onPress={uploadStatement}>
              <Ionicons name="document" size={24} color="#6366f1" />
              <Text style={styles.uploadButtonText}>Upload PDF/CSV</Text>
            </TouchableOpacity>

            <TouchableOpacity style={styles.uploadButton} onPress={uploadImage}>
              <Ionicons name="image" size={24} color="#6366f1" />
              <Text style={styles.uploadButtonText}>Upload Image</Text>
            </TouchableOpacity>
          </View>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f9fafb',
  },
  scrollContent: {
    paddingBottom: 32,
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
  form: {
    padding: 16,
  },
  section: {
    backgroundColor: '#fff',
    padding: 20,
    borderRadius: 16,
    marginBottom: 16,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#1f2937',
    marginBottom: 4,
  },
  sectionSubtitle: {
    fontSize: 14,
    color: '#6b7280',
    marginBottom: 16,
  },
  inputContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#e5e7eb',
    borderRadius: 12,
    paddingHorizontal: 16,
    marginTop: 12,
    backgroundColor: '#f9fafb',
  },
  input: {
    flex: 1,
    height: 48,
    marginLeft: 12,
    fontSize: 16,
    color: '#1f2937',
  },
  label: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1f2937',
    marginTop: 16,
    marginBottom: 8,
  },
  categoryContainer: {
    marginTop: 12,
  },
  categoryChip: {
    paddingHorizontal: 16,
    paddingVertical: 10,
    borderRadius: 20,
    backgroundColor: '#f3f4f6',
    marginRight: 8,
  },
  categoryChipSelected: {
    backgroundColor: '#6366f1',
  },
  categoryText: {
    color: '#6b7280',
    fontSize: 14,
    fontWeight: '500',
  },
  categoryTextSelected: {
    color: '#fff',
  },
  aiButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 12,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#6366f1',
    marginTop: 12,
    gap: 8,
  },
  aiButtonText: {
    color: '#6366f1',
    fontSize: 14,
    fontWeight: '600',
  },
  submitButton: {
    backgroundColor: '#6366f1',
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
    marginTop: 16,
  },
  submitButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  divider: {
    height: 1,
    backgroundColor: '#e5e7eb',
    marginVertical: 8,
  },
  uploadButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 16,
    borderRadius: 12,
    borderWidth: 2,
    borderColor: '#e5e7eb',
    marginTop: 12,
    gap: 12,
  },
  uploadButtonText: {
    color: '#1f2937',
    fontSize: 16,
    fontWeight: '600',
  },
});