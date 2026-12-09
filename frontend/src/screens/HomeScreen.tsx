import React from 'react';
import { SafeAreaView, ScrollView, StyleSheet, Text, View } from 'react-native';

export function HomeScreen() {
  return (
    <SafeAreaView style={styles.safeArea}>
      <ScrollView contentContainerStyle={styles.container}>
        <View style={styles.brandMark}>
          <Text style={styles.brandMarkText}>H</Text>
        </View>
        <Text style={styles.title}>HAWRAF</Text>
        <Text style={styles.slogan}>Na estrada, nunca estás sozinho.</Text>
        <Text style={styles.description}>
          Plataforma que liga condutores a mecânicos e operadores de reboque para obter assistência rodoviária rápida e segura.
        </Text>
        <View style={styles.statusBadge}>
          <Text style={styles.statusText}>Aplicação em fase de desenvolvimento</Text>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safeArea: { flex: 1, backgroundColor: '#102A43' },
  container: {
    flexGrow: 1,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 28,
  },
  brandMark: {
    width: 92,
    height: 92,
    borderRadius: 46,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#F97316',
    marginBottom: 24,
  },
  brandMarkText: { color: '#FFFFFF', fontSize: 48, fontWeight: '800' },
  title: { color: '#FFFFFF', fontSize: 42, fontWeight: '800', letterSpacing: 2 },
  slogan: { color: '#F9FAFB', fontSize: 20, fontWeight: '600', textAlign: 'center', marginTop: 10 },
  description: {
    color: '#D9E2EC',
    fontSize: 16,
    lineHeight: 24,
    textAlign: 'center',
    marginTop: 18,
    maxWidth: 480,
  },
  statusBadge: {
    marginTop: 28,
    borderRadius: 999,
    borderWidth: 1,
    borderColor: '#F97316',
    paddingHorizontal: 16,
    paddingVertical: 10,
  },
  statusText: { color: '#FDBA74', fontSize: 13, fontWeight: '700' },
});
