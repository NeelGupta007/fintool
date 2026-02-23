import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  ActivityIndicator,
  Dimensions,
} from 'react-native';
import { BarChart, PieChart } from 'react-native-gifted-charts';
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { Ionicons } from '@expo/vector-icons';

const EXPO_PUBLIC_BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;
const screenWidth = Dimensions.get('window').width;

interface AnalyticsData {
  total_expenses: number;
  monthly_expenses: Record<string, number>;
  category_breakdown: Record<string, number>;
}

export default function Analytics() {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const fetchAnalytics = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const response = await axios.get(`${EXPO_PUBLIC_BACKEND_URL}/api/analytics`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      setData(response.data);
    } catch (error) {
      console.error('Error fetching analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  const generateColors = (count: number) => {
    const colors = [
      '#6366f1',
      '#ec4899',
      '#8b5cf6',
      '#10b981',
      '#f59e0b',
      '#ef4444',
      '#06b6d4',
      '#84cc16',
      '#f97316',
      '#6366f1',
    ];
    return colors.slice(0, count);
  };

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#6366f1" />
      </View>
    );
  }

  if (!data || data.total_expenses === 0) {
    return (
      <View style={styles.container}>
        <View style={styles.header}>
          <Text style={styles.headerTitle}>Analytics</Text>
        </View>
        <View style={styles.emptyContainer}>
          <Ionicons name="bar-chart-outline" size={64} color="#d1d5db" />
          <Text style={styles.emptyText}>No data available</Text>
          <Text style={styles.emptySubtext}>Add expenses to see analytics</Text>
        </View>
      </View>
    );
  }

  // Prepare monthly data
  const monthlyData = Object.entries(data.monthly_expenses)
    .sort(([a], [b]) => a.localeCompare(b))
    .slice(-6)
    .map(([month, value]) => ({
      value: value,
      label: month.substring(5),
      frontColor: '#6366f1',
    }));

  // Prepare category data
  const categoryColors = generateColors(Object.keys(data.category_breakdown).length);
  const categoryData = Object.entries(data.category_breakdown).map(
    ([category, value], index) => ({
      value: value,
      text: `₹${value.toFixed(0)}`,
      color: categoryColors[index],
      label: category,
    })
  );

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Analytics</Text>
        <View style={styles.totalCard}>
          <Text style={styles.totalLabel}>Total Expenses</Text>
          <Text style={styles.totalAmount}>₹{data.total_expenses.toFixed(2)}</Text>
        </View>
      </View>

      <View style={styles.content}>
        <View style={styles.chartCard}>
          <Text style={styles.chartTitle}>Monthly Expenses (Last 6 Months)</Text>
          {monthlyData.length > 0 ? (
            <BarChart
              data={monthlyData}
              barWidth={40}
              spacing={20}
              roundedTop
              roundedBottom
              hideRules
              xAxisThickness={0}
              yAxisThickness={0}
              yAxisTextStyle={{ color: '#9ca3af' }}
              noOfSections={4}
              maxValue={Math.max(...monthlyData.map(d => d.value)) * 1.2}
              height={200}
              width={screenWidth - 80}
            />
          ) : (
            <Text style={styles.noDataText}>No monthly data</Text>
          )}
        </View>

        <View style={styles.chartCard}>
          <Text style={styles.chartTitle}>Category Breakdown</Text>
          {categoryData.length > 0 ? (
            <View style={styles.pieContainer}>
              <PieChart
                data={categoryData}
                radius={100}
                textColor="#fff"
                textSize={12}
                showText
                showValuesAsLabels
              />
              <View style={styles.legendContainer}>
                {categoryData.map((item, index) => (
                  <View key={index} style={styles.legendItem}>
                    <View style={[styles.legendColor, { backgroundColor: item.color }]} />
                    <Text style={styles.legendText}>{item.label}</Text>
                    <Text style={styles.legendValue}>₹{item.value.toFixed(0)}</Text>
                  </View>
                ))}
              </View>
            </View>
          ) : (
            <Text style={styles.noDataText}>No category data</Text>
          )}
        </View>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f9fafb',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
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
    marginBottom: 16,
  },
  totalCard: {
    backgroundColor: 'rgba(255, 255, 255, 0.2)',
    padding: 16,
    borderRadius: 16,
  },
  totalLabel: {
    color: '#fff',
    fontSize: 14,
    marginBottom: 4,
  },
  totalAmount: {
    color: '#fff',
    fontSize: 32,
    fontWeight: 'bold',
  },
  content: {
    padding: 16,
  },
  chartCard: {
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
  chartTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#1f2937',
    marginBottom: 20,
  },
  pieContainer: {
    alignItems: 'center',
  },
  legendContainer: {
    marginTop: 24,
    width: '100%',
  },
  legendItem: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  legendColor: {
    width: 16,
    height: 16,
    borderRadius: 4,
    marginRight: 12,
  },
  legendText: {
    flex: 1,
    fontSize: 14,
    color: '#1f2937',
  },
  legendValue: {
    fontSize: 14,
    fontWeight: '600',
    color: '#6b7280',
  },
  emptyContainer: {
    alignItems: 'center',
    marginTop: 80,
  },
  emptyText: {
    fontSize: 20,
    fontWeight: '600',
    color: '#6b7280',
    marginTop: 16,
  },
  emptySubtext: {
    fontSize: 14,
    color: '#9ca3af',
    marginTop: 8,
  },
  noDataText: {
    textAlign: 'center',
    color: '#9ca3af',
    fontSize: 14,
    marginTop: 20,
  },
});