import React from 'react';
import { StatusBar } from 'expo-status-bar';

import { AuthProvider } from './src/contexts/AuthContext';
import { RequestProvider } from './src/contexts/RequestContext';
import { VehicleProvider } from './src/contexts/VehicleContext';
import { RootNavigator } from './src/navigation/RootNavigator';

export default function App() {
  return (
    <AuthProvider>
      <RequestProvider>
        <VehicleProvider>
          <StatusBar style="dark" />
          <RootNavigator />
        </VehicleProvider>
      </RequestProvider>
    </AuthProvider>
  );
}
