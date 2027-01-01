import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import {
  HomeScreen,
  LoginScreen,
  RecoveryScreen,
  RegisterCustomerScreen,
  RegisterCompanyScreen,
  VerifyContactScreen,
  ProviderChoiceScreen,
  EmployeeLoginScreen,
} from '../screens/AuthScreens';
import { ClientHomeScreen, VehiclesScreen, ProblemScreen, DiagnosisScreen, LocationConfirmScreen } from '../screens/CustomerScreens';
import { ProviderSelectionScreen, RequestSummaryScreen, TrackingScreen, EditRequestScreen, BudgetScreen, type RequestDraft } from '../screens/RequestFlowScreens';
import { ComplaintsScreen, CustomerHistoryScreen, CustomerProfileScreen, CustomerReviewScreen, PaymentStatusScreen, QrValidationScreen, ServiceCompletionScreen } from '../screens/CustomerLifecycleScreens';

export type RootStackParamList = {
  Home: undefined;
  Login: undefined;
  ProviderChoice: undefined;
  EmployeeLogin: undefined;
  RegisterCustomer: undefined;
  RegisterCompany: undefined;
  Recovery: undefined;
  VerifyContact: { phone?: string; purpose?: 'customer' | 'company' } | undefined;
  ClientHome: undefined;
  Vehicles: undefined;
  Problem: { selected?: string[]; description?: string } | undefined;
  Diagnosis: { selected: string[]; description?: string; answers?: Record<string, string> };
  LocationConfirm: { selected?: string[]; answers?: Record<string, string>; description?: string } | undefined;
  History: undefined;
  CustomerProfile: undefined;
  QrValidation: { requestId: string };
  ServiceCompletion: { requestId: string };
  PaymentStatus: { requestId: string };
  CustomerReview: { requestId: string };
  Complaints: { requestId?: string; category?: string } | undefined;
  ProviderSelection: { request: RequestDraft; replaceRequestId?: string };
  RequestSummary: { request: RequestDraft; providerId: string; replaceRequestId?: string };
  Tracking: { request: RequestDraft; providerId: string; requestId: string };
  EditRequest: { request: RequestDraft; providerId: string; requestId: string; editSection?: 'location' | 'vehicle' | 'problem' | 'all' };
  Budget: { requestId: string; providerId: string; status?: 'Pendente de aprovação' | 'Aprovado' | 'Rejeitado' };
};

const Stack = createNativeStackNavigator<RootStackParamList>();

export function RootNavigator() {
  return (
    <NavigationContainer>
      <Stack.Navigator screenOptions={{ headerShown: false }}>
        <Stack.Screen name="Home" component={HomeScreen} />
        <Stack.Screen name="Login" component={LoginScreen} />
        <Stack.Screen name="ProviderChoice" component={ProviderChoiceScreen} />
        <Stack.Screen name="EmployeeLogin" component={EmployeeLoginScreen} />
        <Stack.Screen name="RegisterCustomer" component={RegisterCustomerScreen} />
        <Stack.Screen name="RegisterCompany" component={RegisterCompanyScreen} />
        <Stack.Screen name="Recovery" component={RecoveryScreen} />
        <Stack.Screen name="VerifyContact" component={VerifyContactScreen} />
        <Stack.Screen name="ClientHome" component={ClientHomeScreen} />
        <Stack.Screen name="Vehicles" component={VehiclesScreen} />
        <Stack.Screen name="Problem" component={ProblemScreen} />
        <Stack.Screen name="Diagnosis" component={DiagnosisScreen} />
        <Stack.Screen name="LocationConfirm" component={LocationConfirmScreen} />
        <Stack.Screen name="History" component={CustomerHistoryScreen} />
        <Stack.Screen name="CustomerProfile" component={CustomerProfileScreen} />
        <Stack.Screen name="QrValidation" component={QrValidationScreen} />
        <Stack.Screen name="ServiceCompletion" component={ServiceCompletionScreen} />
        <Stack.Screen name="PaymentStatus" component={PaymentStatusScreen} />
        <Stack.Screen name="CustomerReview" component={CustomerReviewScreen} />
        <Stack.Screen name="Complaints" component={ComplaintsScreen} />
        <Stack.Screen name="ProviderSelection" component={ProviderSelectionScreen} />
        <Stack.Screen name="RequestSummary" component={RequestSummaryScreen} />
        <Stack.Screen name="Tracking" component={TrackingScreen} />
        <Stack.Screen name="EditRequest" component={EditRequestScreen} />
        <Stack.Screen name="Budget" component={BudgetScreen} />
      </Stack.Navigator>
    </NavigationContainer>
  );
}
