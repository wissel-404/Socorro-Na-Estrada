import React, { useState } from 'react';
import {
  Image,
  ImageBackground,
  Pressable,
  SafeAreaView,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native';
import type { KeyboardTypeOptions } from 'react-native';
import type { NativeStackScreenProps } from '@react-navigation/native-stack';
import { PrimaryButton } from '../components/PrimaryButton';
import { theme } from '../constants/theme';
import { SvgXml } from 'react-native-svg';
import type { RootStackParamList } from '../navigation/RootNavigator';

type WelcomeProps = NativeStackScreenProps<RootStackParamList, 'Home'>;
type LoginProps = NativeStackScreenProps<RootStackParamList, 'Login'>;
type RegisterProps = NativeStackScreenProps<RootStackParamList, 'RegisterCustomer'>;
type CompanyProps = NativeStackScreenProps<RootStackParamList, 'RegisterCompany'>;
type RecoveryProps = NativeStackScreenProps<RootStackParamList, 'Recovery'>;
type VerifyProps = NativeStackScreenProps<RootStackParamList, 'VerifyContact'>;
type ProviderChoiceProps = NativeStackScreenProps<RootStackParamList, 'ProviderChoice'>;
type EmployeeLoginProps = NativeStackScreenProps<RootStackParamList, 'EmployeeLogin'>;

const brandLogo = require('../assets/logo-socorro-na-estrada.png');
const homeBackground = require('../assets/home-assistencia-background.png');
const icons = {
  worker: '<svg viewBox="0 0 48 48"><path fill="#171717" d="M19.499 8.5a6.5 6.5 0 1 1-13 0a6.5 6.5 0 0 1 13 0"/><path fill="#171717" d="M13 16.5c-2.37 0-4.2.08-5.56.18-2.07.15-3.7 1.64-4.14 3.65A85 85 0 0 0 1.7 30.66a3.27 3.27 0 0 0 3.05 3.58q.84.06 1.92.11l.67 9.02c.11 1.5 1.19 2.8 2.74 2.97a27 27 0 0 0 5.83 0c1.56-.17 2.64-1.47 2.75-2.97l.08-1.1c-.2-1.7-.24-3.46-.24-5.27 0-2.14.11-3.93.24-5.28.27-2.88 2.13-5.4 4.89-6.4a84 84 0 0 0-.93-4.98c-.44-2.01-2.07-3.5-4.14-3.65A75 75 0 0 0 13 16.5Zm21 6c-.72 0-1.35.05-1.89.11-1.67.2-2.93 1.34-3.51 2.75-.31.75-.59 1.54-.83 2.34-.82.06-1.52.13-2.1.2-2.19.27-3.75 1.99-3.95 4.11A53 53 0 0 0 21.5 37c0 2.04.11 3.73.23 4.99.2 2.12 1.76 3.85 3.95 4.11 1.7.2 4.35.4 8.32.4s6.63-.2 8.33-.4c2.19-.26 3.75-1.99 3.95-4.11.12-1.26.23-2.95.23-4.99s-.11-3.73-.23-4.99c-.2-2.12-1.76-3.84-3.95-4.11-.58-.07-1.28-.14-2.1-.2-.24-.8-.52-1.59-.83-2.34-.58-1.41-1.84-2.55-3.51-2.75A16 16 0 0 0 34 22.5Z"/></svg>',
  work: '<svg viewBox="0 0 512 512"><path fill="#E51B35" d="M42 262a555 555 0 0 0 171 37v43h85v-43a601 601 0 0 0 171-36v163H42zm278-198 21 21v43h128v111a605 605 0 0 1-204 38h-16a599 599 0 0 1-207-39V128h128V85l21-21zM213 107v21h85v-21z"/></svg>',
  time: '<svg viewBox="0 0 24 24"><path fill="#fff" d="m13 11.6 2.7 2.7c.4.4.4 1 0 1.4s-1 .4-1.4 0l-3-3-.2-.2c-.1-.2-.1-.3-.1-.5V7c0-.5.3-.8.7-1 .7-.1 1.2.4 1.3 1zM12 22c-1.8-.1-3.5-.7-4.9-1.7C1.1 16.7.5 9.1 5.2 4.7a9.8 9.8 0 0 1 3.1-2 10.2 10.2 0 0 1 4.4-.7c1.8.1 3.5.7 4.9 1.7 5.3 3.6 5.8 11.2 1.2 15.6a9.8 9.8 0 0 1-3.1 2 10 10 0 0 1-3.7.7m0-18a8 8 0 0 0-4.4 1.7C2 9.7 3.5 17.7 9.6 19.6a8 8 0 0 0 7.4-1.4c5-4 3.5-12-2.6-13.9a8 8 0 0 0-2.4-.3"/></svg>',
  shield: '<svg viewBox="0 0 24 24"><path fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" d="m12 3 7 3v5a7 7 0 0 1-2.5 5L12 20l-4.5-4A7 7 0 0 1 5 11V6zm-3 9 2.5 2.5L16 9"/></svg>',
  location: '<svg viewBox="0 0 24 24"><path fill="#fff" d="M12 2C8.7 2 6 4.9 6 8.4c0 5.1 5.2 9.2 5.4 9.4.4.3.8.3 1.2 0 .2-.2 5.4-4.3 5.4-9.4C18 4.9 15.3 2 12 2m0 13.7c-1.3-1.2-4-4.1-4-7.3C8 6 9.8 4 12 4s4 2 4 4.4c0 3.2-2.7 6.1-4 7.3m0-10a2 2 0 1 0 0 4 2 2 0 0 0 0-4"/></svg>',
  documents: '<svg viewBox="0 0 512 512"><path fill="#171717" d="M298 248h-70a12 12 0 0 1-12-12v-72a4 4 0 0 1 7-3l78 80a4 4 0 0 1-3 7M197 267a44 44 0 0 1-13-31v-92h-72a64 64 0 0 0-64 64v224a64 64 0 0 0 64 64h144a64 64 0 0 0 64-64V280h-92a44 44 0 0 1-31-13m175-147h70a4 4 0 0 0 3-7l-78-80a4 4 0 0 0-7 3v72a12 12 0 0 0 12 12m0 32a44 44 0 0 1-44-44V16H220a60 60 0 0 0-60 60v36h42a41 41 0 0 1 29 12l109 111a41 41 0 0 1 12 29v136h53c33 0 59-27 59-60V152z"/></svg>',
  license: '<svg viewBox="0 0 24 24"><g fill="none" stroke="#171717" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5"><path d="M12.75 21.25h-5.5a2.5 2.5 0 0 1-2.5-2.5V5.25a2.5 2.5 0 0 1 2.5-2.5h6.5l5.5 5.5V12"/><path d="M13.75 2.75v3.5a2 2 0 0 0 2 2h3.5m-11 3h4m-4 3.25h2.5"/><circle cx="17" cy="15.75" r="2.75"/><path d="M15.5 18.25v3l1.5-1l1.5 1v-3"/></g></svg>',
  picture: '<svg viewBox="0 0 1024 1024"><path fill="#171717" d="M928 160H96c-18 0-32 14-32 32v640c0 18 14 32 32 32h832c18 0 32-14 32-32V192c0-18-14-32-32-32M338 304a64 64 0 1 1 0 128 64 64 0 0 1 0-128m514 437a8 8 0 0 1-5 2H177a8 8 0 0 1-6-13l170-202a8 8 0 0 1 12 0l99 118 158-188a8 8 0 0 1 12 0l230 272a8 8 0 0 1-1 11"/></svg>',
};

function Brand({ compact = false, home = false }: { compact?: boolean; home?: boolean }) {
  return (
    <View style={[styles.brand, compact && styles.brandCompact, home && styles.brandHome]}>
      <Image
        accessibilityLabel="Logótipo Socorro na Estrada"
        resizeMode="contain"
        source={brandLogo}
        style={[styles.brandLogo, compact && styles.brandLogoCompact, home && styles.brandLogoHome]}
      />
    </View>
  );
}

function ScreenFrame({
  children,
  title,
  subtitle,
  onBack,
}: {
  children: React.ReactNode;
  title: string;
  subtitle: string;
  onBack: () => void;
}) {
  return (
    <SafeAreaView style={styles.safeArea}>
      <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={styles.page}>
        <View style={styles.topBar}>
          <Pressable accessibilityRole="button" accessibilityLabel="Voltar" onPress={onBack} style={styles.backButton}>
            <Text style={styles.backArrow}>‹</Text>
            <Text style={styles.backLabel}>Voltar</Text>
          </Pressable>
          <Brand compact />
        </View>
        <View style={styles.formIntro}>
          <Text style={styles.heading}>{title}</Text>
          <Text style={styles.subtitle}>{subtitle}</Text>
        </View>
        {children}
      </ScrollView>
    </SafeAreaView>
  );
}

function Field({
  label,
  value,
  onChangeText,
  placeholder,
  keyboardType = 'default',
  error,
  secureTextEntry = false,
  autoCapitalize = 'sentences',
}: {
  label: string;
  value: string;
  onChangeText: (value: string) => void;
  placeholder: string;
  keyboardType?: KeyboardTypeOptions;
  error?: string;
  secureTextEntry?: boolean;
  autoCapitalize?: 'none' | 'sentences' | 'words' | 'characters';
}) {
  return (
    <View style={styles.fieldWrap}>
      <Text style={styles.fieldLabel}>{label}</Text>
      <TextInput
        accessibilityLabel={label}
        autoCapitalize={autoCapitalize}
        keyboardType={keyboardType}
        onChangeText={onChangeText}
        placeholder={placeholder}
        placeholderTextColor="#8291A3"
        secureTextEntry={secureTextEntry}
        style={[styles.input, error ? styles.inputError : undefined]}
        value={value}
      />
      {error ? <Text style={styles.errorText}>{error}</Text> : null}
    </View>
  );
}

function PhoneField({ value, onChangeText, error }: { value: string; onChangeText: (value: string) => void; error?: string }) {
  return (
    <View style={styles.fieldWrap}>
      <Text style={styles.fieldLabel}>Número de telefone</Text>
      <View style={[styles.phoneInput, error ? styles.inputError : undefined]}>
        <Text style={styles.phonePrefix}>+244</Text>
        <View style={styles.phoneDivider} />
        <TextInput
          accessibilityLabel="Número de telefone"
          keyboardType="phone-pad"
          maxLength={9}
          onChangeText={(text) => onChangeText(text.replace(/\D/g, ''))}
          placeholder="923 000 000"
          placeholderTextColor="#8291A3"
          style={styles.phoneTextInput}
          value={value}
        />
      </View>
      {error ? <Text style={styles.errorText}>{error}</Text> : null}
    </View>
  );
}

function PasswordField({
  label,
  value,
  onChangeText,
  error,
}: {
  label: string;
  value: string;
  onChangeText: (value: string) => void;
  error?: string;
}) {
  const [visible, setVisible] = useState(false);
  return (
    <View style={styles.fieldWrap}>
      <Text style={styles.fieldLabel}>{label}</Text>
      <View style={[styles.passwordInput, error ? styles.inputError : undefined]}>
        <TextInput
          accessibilityLabel={label}
          autoCapitalize="none"
          onChangeText={onChangeText}
          placeholder="Mínimo de 8 caracteres"
          placeholderTextColor="#8291A3"
          secureTextEntry={!visible}
          style={styles.passwordTextInput}
          value={value}
        />
        <Pressable accessibilityRole="button" accessibilityLabel={visible ? 'Ocultar palavra-passe' : 'Mostrar palavra-passe'} onPress={() => setVisible(!visible)} style={styles.eyeButton}>
          <View style={styles.eyeShape}><View style={styles.eyePupil} /></View>
          {!visible ? <View style={styles.eyeSlash} /> : null}
        </Pressable>
      </View>
      {error ? <Text style={styles.errorText}>{error}</Text> : null}
    </View>
  );
}

function InlineLink({ label, onPress, align = 'left' }: { label: string; onPress: () => void; align?: 'left' | 'center' | 'right' }) {
  return (
    <Pressable accessibilityRole="button" onPress={onPress} style={[styles.linkWrap, align === 'center' && styles.linkCentered, align === 'right' && styles.linkRight]}>
      <Text style={styles.linkText}>{label}</Text>
    </Pressable>
  );
}

function BackendNote({ children }: { children: string }) {
  return (
    <View style={styles.note}>
      <Text style={styles.noteTitle}>Protótipo de interface</Text>
      <Text style={styles.noteText}>{children}</Text>
    </View>
  );
}

function validPhone(phone: string) {
  return /^9\d{8}$/.test(phone);
}

export function HomeScreen({ navigation }: WelcomeProps) {
  return (
    <ImageBackground imageStyle={styles.homeBackgroundImage} resizeMode="cover" source={homeBackground} style={styles.welcomeSafeArea}>
      <View pointerEvents="none" style={styles.homeImageShade} />
      <SafeAreaView style={styles.homeContent}>
        <View style={styles.homeTop}>
          <View style={styles.homeLogoCard}>
            <Brand home />
          </View>
        </View>
        <View style={styles.heroHeading}>
            <View style={styles.locationTag}>
              <View style={styles.locationDot} />
              <Text style={styles.locationTagText}>ASSISTÊNCIA RODOVIÁRIA EM LUANDA</Text>
            </View>
            <Text style={styles.welcomeTitle}>
              Na estrada,{"\n"}nunca estás{"\n"}<Text style={styles.welcomeTitleAccent}>sozinho.</Text>
            </Text>
        </View>
        <View style={styles.homeBottomPanel}>
          <View style={styles.homeFeatureDock}>
            <View style={styles.featureItem}>
              <View style={styles.featureIconWrap}><SvgXml xml={icons.time} width={21} height={21} /></View>
              <Text style={styles.featureText}>Assistência{"\n"}rápida</Text>
            </View>
            <View style={styles.featureDivider} />
            <View style={styles.featureItem}>
              <View style={styles.featureIconWrap}><SvgXml xml={icons.shield} width={21} height={21} /></View>
              <Text style={styles.featureText}>Prestadores{"\n"}verificados</Text>
            </View>
            <View style={styles.featureDivider} />
            <View style={styles.featureItem}>
              <View style={styles.featureIconWrap}><SvgXml xml={icons.location} width={25} height={25} /></View>
              <Text style={styles.featureText}>Em qualquer{"\n"}lugar</Text>
            </View>
          </View>
          <View style={styles.welcomeActions}>
            <PrimaryButton label="Entrar" onPress={() => navigation.navigate('Login')} />
            <Pressable accessibilityRole="button" onPress={() => navigation.navigate('RegisterCustomer')} style={styles.outlineButtonOnDark}>
              <Text style={styles.outlineButtonOnDarkText}>Criar conta</Text>
            </Pressable>
            <Pressable accessibilityRole="button" onPress={() => navigation.navigate('ProviderChoice')} style={styles.providerLink}>
              <Text style={styles.providerLinkText}>Sou prestador de assistência</Text>
              <Text style={styles.providerArrow}>›</Text>
            </Pressable>
          </View>
        </View>
      </SafeAreaView>
    </ImageBackground>
  );
}

export function LoginScreen({ navigation }: LoginProps) {
  const [phone, setPhone] = useState('');
  const [password, setPassword] = useState('');
  const [errors, setErrors] = useState<{ phone?: string; password?: string }>({});
  const [notice, setNotice] = useState('');
  const submit = () => {
    const next = {
      phone: validPhone(phone) ? undefined : 'Introduz um número angolano com 9 dígitos.',
      password: password ? undefined : 'Introduz a tua palavra-passe.',
    };
    setErrors(next);
    if (!next.phone && !next.password) {
      setNotice('');
      navigation.navigate('ClientHome');
    }
  };
  return (
    <ScreenFrame title="Bem-vindo de volta" subtitle="Inicia sessão para continuares." onBack={() => navigation.goBack()}>
      <View style={styles.form}>
        <PhoneField value={phone} onChangeText={setPhone} error={errors.phone} />
        <PasswordField label="Palavra-passe" value={password} onChangeText={setPassword} error={errors.password} />
        <InlineLink label="Esqueceste-te da palavra-passe?" onPress={() => navigation.navigate('Recovery')} align="center" />
        <PrimaryButton label="Entrar" onPress={submit} />
        {notice ? <BackendNote>{notice}</BackendNote> : null}
        <Text style={styles.switchPrompt}>Ainda não tens conta?</Text>
        <InlineLink label="Criar conta de cliente" onPress={() => navigation.navigate('RegisterCustomer')} align="center" />
      </View>
    </ScreenFrame>
  );
}

export function ProviderChoiceScreen({ navigation }: ProviderChoiceProps) {
  return (
    <ScreenFrame title="Área de prestadores" subtitle="Como queres aceder à plataforma?" onBack={() => navigation.goBack()}>
      <View style={styles.form}>
        <Pressable accessibilityRole="button" onPress={() => navigation.navigate('EmployeeLogin')} style={styles.choiceCard}>
          <View style={styles.choiceIcon}><SvgXml xml={icons.worker} width={27} height={27} /></View>
          <View style={styles.choiceCopy}>
            <Text style={styles.choiceEyebrow}>JÁ TRABALHO NUMA EMPRESA</Text>
            <Text style={styles.choiceTitle}>Entrar na minha conta de funcionário</Text>
            <Text style={styles.choiceDescription}>Acede com o e-mail e a palavra-passe da tua conta.</Text>
          </View>
          <Text style={styles.choiceArrow}>›</Text>
        </Pressable>
        <Pressable accessibilityRole="button" onPress={() => navigation.navigate('RegisterCompany')} style={styles.choiceCard}>
          <View style={[styles.choiceIcon, styles.choiceIconAccent]}><SvgXml xml={icons.work} width={26} height={26} /></View>
          <View style={styles.choiceCopy}>
            <Text style={styles.choiceEyebrow}>REPRESENTO UMA EMPRESA</Text>
            <Text style={styles.choiceTitle}>Registar empresa prestadora</Text>
            <Text style={styles.choiceDescription}>Cria o perfil da empresa e apresenta os seus serviços.</Text>
          </View>
          <Text style={styles.choiceArrow}>›</Text>
        </Pressable>
      </View>
    </ScreenFrame>
  );
}

export function EmployeeLoginScreen({ navigation }: EmployeeLoginProps) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [errors, setErrors] = useState<{ email?: string; password?: string }>({});
  const [notice, setNotice] = useState('');
  const submit = () => {
    const next = {
      email: /^\S+@\S+\.\S+$/.test(email) ? undefined : 'Introduz um endereço de e-mail válido.',
      password: password ? undefined : 'Introduz a tua palavra-passe.',
    };
    setErrors(next);
    setNotice(!next.email && !next.password ? 'A autenticação será ligada ao servidor numa próxima etapa.' : '');
  };
  return (
    <ScreenFrame title="Conta de funcionário" subtitle="Entra com os dados associados à tua empresa." onBack={() => navigation.goBack()}>
      <View style={styles.form}>
        <Field label="E-mail" value={email} onChangeText={setEmail} placeholder="nome@empresa.com" keyboardType="email-address" autoCapitalize="none" error={errors.email} />
        <PasswordField label="Palavra-passe" value={password} onChangeText={setPassword} error={errors.password} />
        <InlineLink label="Esqueceste-te da palavra-passe?" onPress={() => navigation.navigate('Recovery')} align="center" />
        <PrimaryButton label="Entrar" onPress={submit} />
        {notice ? <BackendNote>{notice}</BackendNote> : null}
      </View>
    </ScreenFrame>
  );
}

export function RegisterCustomerScreen({ navigation }: RegisterProps) {
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmation, setConfirmation] = useState('');
  const [accepted, setAccepted] = useState(false);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const submit = () => {
    const next: Record<string, string> = {};
    if (name.trim().length < 3) next.name = 'Indica o teu nome completo.';
    if (!validPhone(phone)) next.phone = 'Introduz um número angolano com 9 dígitos.';
    if (email && !/^\S+@\S+\.\S+$/.test(email)) next.email = 'Verifica o endereço de e-mail.';
    if (password.length < 8) next.password = 'Usa pelo menos 8 caracteres.';
    if (confirmation !== password) next.confirmation = 'As palavras-passe não coincidem.';
    if (!accepted) next.terms = 'Aceita os termos para continuar.';
    setErrors(next);
    if (Object.keys(next).length === 0) navigation.navigate('VerifyContact', { phone, purpose: 'customer' });
  };
  return (
    <ScreenFrame title="Criar conta" subtitle="Regista-te para pedir assistência quando precisares." onBack={() => navigation.goBack()}>
      <View style={styles.form}>
        <Field label="Nome completo" value={name} onChangeText={setName} placeholder="Como te chamamos?" error={errors.name} autoCapitalize="words" />
        <PhoneField value={phone} onChangeText={setPhone} error={errors.phone} />
        <Field label="E-mail (opcional)" value={email} onChangeText={setEmail} placeholder="nome@exemplo.com" keyboardType="email-address" autoCapitalize="none" error={errors.email} />
        <PasswordField label="Palavra-passe" value={password} onChangeText={setPassword} error={errors.password} />
        <PasswordField label="Confirmar palavra-passe" value={confirmation} onChangeText={setConfirmation} error={errors.confirmation} />
        <Pressable accessibilityRole="checkbox" accessibilityState={{ checked: accepted }} onPress={() => setAccepted(!accepted)} style={styles.checkboxRow}>
          <View style={[styles.checkbox, accepted && styles.checkboxChecked]}>{accepted ? <Text style={styles.checkmark}>✓</Text> : null}</View>
          <Text style={styles.termsText}>Li e aceito os Termos de utilização e a Política de privacidade.</Text>
        </Pressable>
        {errors.terms ? <Text style={styles.errorText}>{errors.terms}</Text> : null}
        <PrimaryButton label="Continuar" onPress={submit} />
        <Text style={styles.switchPrompt}>Já tens conta?</Text>
        <InlineLink label="Entrar" onPress={() => navigation.navigate('Login')} align="center" />
      </View>
    </ScreenFrame>
  );
}

const companyServices = ['Reboque', 'Bateria', 'Pneu furado', 'Mecânica móvel', 'Abertura de viatura'];

export function RegisterCompanyScreen({ navigation }: CompanyProps) {
  const [step, setStep] = useState(0);
  const [companyName, setCompanyName] = useState('');
  const [nif, setNif] = useState('');
  const [phone, setPhone] = useState('');
  const [email, setEmail] = useState('');
  const [address, setAddress] = useState('');
  const [services, setServices] = useState<string[]>([]);
  const [prices, setPrices] = useState<Record<string, string>>({});
  const [stepError, setStepError] = useState('');
  const toggleService = (service: string) => setServices((current) => current.includes(service) ? current.filter((item) => item !== service) : [...current, service]);
  const next = () => {
    setStepError('');
    if (step === 0 && (!companyName.trim() || !nif.trim() || !validPhone(phone) || !address.trim())) {
      setStepError('Preenche o nome, NIF, telefone e endereço da empresa.');
      return;
    }
    if (step === 2 && services.length === 0) {
      setStepError('Selecciona pelo menos um serviço.');
      return;
    }
    if (step < 3) setStep(step + 1);
  };
  const finish = () => {
    if (!validPhone(phone)) return;
    navigation.navigate('VerifyContact', { phone, purpose: 'company' });
  };
  const stepTitles = ['Dados da empresa', 'Documentos', 'Serviços e preços', 'Revisão'];
  return (
    <ScreenFrame title="Registar empresa" subtitle="Cria o perfil da tua empresa prestadora em poucos passos." onBack={() => step > 0 ? setStep(step - 1) : navigation.goBack()}>
      <View style={styles.form}>
        <View style={styles.stepHeader}>
          <Text style={styles.stepLabel}>PASSO {step + 1} DE 4</Text>
          <Text style={styles.stepTitle}>{stepTitles[step]}</Text>
          <View style={styles.progressTrack}><View style={[styles.progressFill, { width: `${((step + 1) / 4) * 100}%` }]} /></View>
        </View>
        {step === 0 ? <>
          <Field label="Nome da empresa" value={companyName} onChangeText={setCompanyName} placeholder="Nome comercial" error={stepError && !companyName ? stepError : undefined} />
          <Field label="NIF" value={nif} onChangeText={setNif} placeholder="Número de identificação fiscal" keyboardType="number-pad" />
          <PhoneField value={phone} onChangeText={setPhone} />
          <Field label="E-mail" value={email} onChangeText={setEmail} placeholder="empresa@exemplo.com" keyboardType="email-address" autoCapitalize="none" />
          <Field label="Endereço" value={address} onChangeText={setAddress} placeholder="Rua, bairro e município" />
          <View style={styles.locationHint}><SvgXml xml={icons.location.replace('#fff', theme.colors.accent)} width={22} height={22} /><Text style={styles.locationHintText}>A localização exacta poderá ser adicionada no perfil da empresa.</Text></View>
        </> : null}
        {step === 1 ? <>
          <Text style={styles.sectionCopy}>Prepara os documentos para validação da empresa. O carregamento será ligado ao serviço de ficheiros quando o backend estiver disponível.</Text>
          {[
            { label: 'Documento de identificação da empresa', icon: icons.documents },
            { label: 'Licença de actividade', icon: icons.license },
            { label: 'Fotografias da empresa', icon: icons.picture },
          ].map(({ label, icon }) => (
            <View key={label} style={styles.documentRow}>
              <View style={styles.documentIcon}><SvgXml xml={icon} width={22} height={22} /></View>
              <View style={styles.documentCopy}><Text style={styles.documentTitle}>{label}</Text><Text style={styles.documentStatus}>Carregamento por configurar</Text></View>
              <Text style={styles.documentArrow}>›</Text>
            </View>
          ))}
          <BackendNote>Esta etapa é uma estrutura visual. Ainda não guarda nem envia ficheiros.</BackendNote>
        </> : null}
        {step === 2 ? <>
          <Text style={styles.sectionCopy}>Selecciona os serviços disponíveis e indica um preço inicial em kwanzas. Aceitamos valores inteiros entre 1 e 1.000.000 Kz.</Text>
          {companyServices.map((service) => {
            const selected = services.includes(service);
            return (
              <View key={service} style={[styles.serviceCard, selected && styles.serviceCardSelected]}>
                <Pressable accessibilityRole="checkbox" accessibilityState={{ checked: selected }} onPress={() => toggleService(service)} style={styles.serviceSelect}>
                  <View style={[styles.checkbox, selected && styles.checkboxChecked]}>{selected ? <Text style={styles.checkmark}>✓</Text> : null}</View>
                  <Text style={styles.serviceName}>{service}</Text>
                </Pressable>
                {selected ? <View style={styles.priceInputWrap}><Text style={styles.priceCurrency}>Kz</Text><Pressable accessibilityRole="button" accessibilityLabel="Diminuir preço" onPress={() => setPrices((current) => ({ ...current, [service]: String(Math.max(1, Number(current[service] || 1) - 1000)) }))} style={styles.priceStepper}><Text style={styles.priceStepperText}>−</Text></Pressable><TextInput accessibilityLabel={`Preço de ${service} em kwanzas`} keyboardType="number-pad" onChangeText={(value) => { const digits = value.replace(/\D/g, '').slice(0, 7); const amount = digits ? Math.min(1000000, Number(digits)) : 0; setPrices((current) => ({ ...current, [service]: amount ? String(amount) : '' })); }} placeholder="1–1.000.000" placeholderTextColor="#8291A3" style={styles.priceInput} value={prices[service] ?? ''} /><Pressable accessibilityRole="button" accessibilityLabel="Aumentar preço" onPress={() => setPrices((current) => ({ ...current, [service]: String(Math.min(1000000, Number(current[service] || 0) + 1000)) }))} style={styles.priceStepper}><Text style={styles.priceStepperText}>＋</Text></Pressable></View> : null}
              </View>
            );
          })}
        </> : null}
        {step === 3 ? <>
          <Text style={styles.sectionCopy}>Confirma os dados antes de enviar o registo para análise.</Text>
          <View style={styles.summaryCard}>
            <SummaryRow label="Empresa" value={companyName || '—'} />
            <SummaryRow label="NIF" value={nif || '—'} />
            <SummaryRow label="Telefone" value={phone ? `+244 ${phone}` : '—'} />
            <SummaryRow label="Endereço" value={address || '—'} />
            <SummaryRow label="Serviços" value={services.length ? services.join(', ') : 'Ainda não seleccionados'} />
          </View>
          <BackendNote>Depois de ligado ao servidor, a equipa HAWRAF analisará os dados. A empresa só receberá pedidos após aprovação.</BackendNote>
        </> : null}
        {stepError ? <Text style={styles.errorText}>{stepError}</Text> : null}
        {step < 3 ? <PrimaryButton label="Continuar" onPress={next} /> : <PrimaryButton label="Submeter para aprovação" onPress={finish} />}
      </View>
    </ScreenFrame>
  );
}

function SummaryRow({ label, value }: { label: string; value: string }) {
  return <View style={styles.summaryRow}><Text style={styles.summaryLabel}>{label}</Text><Text style={styles.summaryValue}>{value}</Text></View>;
}

export function RecoveryScreen({ navigation }: RecoveryProps) {
  const [phone, setPhone] = useState('');
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const requestCode = () => {
    if (!validPhone(phone)) {
      setError('Introduz um número angolano com 9 dígitos.');
      setNotice('');
      return;
    }
    setError('');
    setNotice('O envio do código será ligado ao serviço de autenticação.');
  };
  return (
    <ScreenFrame title="Recuperar palavra-passe" subtitle="Indica o telefone associado à tua conta para receberes instruções." onBack={() => navigation.goBack()}>
      <View style={styles.form}>
        <PhoneField value={phone} onChangeText={setPhone} error={error} />
        <PrimaryButton label="Enviar código" onPress={requestCode} />
        {notice ? <BackendNote>{notice}</BackendNote> : null}
        <InlineLink label="Voltar ao início de sessão" onPress={() => navigation.navigate('Login')} align="center" />
      </View>
    </ScreenFrame>
  );
}

export function VerifyContactScreen({ navigation, route }: VerifyProps) {
  const [code, setCode] = useState('');
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const phoneDigits = (route.params?.phone ?? '').replace(/\D/g, '');
  const phone = phoneDigits.length > 9 ? phoneDigits.slice(-9) : phoneDigits;
  const submit = () => {
    if (!/^\d{6}$/.test(code)) {
      setError('Introduz o código de 6 dígitos.');
      setNotice('');
      return;
    }
    setError('');
    setNotice('');
    if (route.params?.purpose === 'customer') navigation.navigate('ClientHome');
    else setNotice('Contacto confirmado no protótipo. A submissão real será ligada ao servidor.');
  };
  return (
    <ScreenFrame title="Verifica o teu número" subtitle="Introduz o código enviado para confirmares o contacto." onBack={() => navigation.goBack()}>
      <View style={styles.form}>
        {phone ? <View style={styles.sentTo}><Text style={styles.sentToLabel}>Código enviado para</Text><Text style={styles.sentToPhone}>+244 {phone}</Text></View> : null}
        <Field label="Código de verificação" value={code} onChangeText={(value) => setCode(value.replace(/\D/g, '').slice(0, 6))} placeholder="000000" keyboardType="number-pad" error={error} autoCapitalize="none" />
        <PrimaryButton label="Verificar" onPress={submit} />
        {notice ? <BackendNote>{notice}</BackendNote> : null}
        <InlineLink label="Reenviar código" onPress={() => setNotice('O reenvio será ligado ao serviço de autenticação.')} align="center" />
        <InlineLink label="Alterar número de telefone" onPress={() => navigation.goBack()} align="center" />
        <View style={styles.infoCard}><Text style={styles.infoCardText}>Para proteger a tua conta, o número só será confirmado depois da validação do código.</Text></View>
      </View>
    </ScreenFrame>
  );
}

const styles = StyleSheet.create({
  safeArea: { flex: 1, backgroundColor: theme.colors.background },
  page: { flexGrow: 1, paddingHorizontal: 24, paddingBottom: 40 },
  topBar: { height: 78, marginTop: 8, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' },
  backButton: { minWidth: 64, flexDirection: 'row', alignItems: 'center', justifyContent: 'flex-start', gap: 4 },
  backArrow: { color: theme.colors.primary, fontSize: 24, lineHeight: 26 },
  backLabel: { color: theme.colors.textMuted, fontSize: 13, fontWeight: '600' },
  brand: { alignItems: 'center', justifyContent: 'center', backgroundColor: '#FFFFFF', borderRadius: 12, paddingHorizontal: 8, paddingVertical: 5 },
  brandCompact: { paddingHorizontal: 5, paddingVertical: 3, borderRadius: 9, marginRight: -12 },
  brandHome: { width: '100%', backgroundColor: 'transparent', paddingHorizontal: 0, paddingVertical: 0 },
  brandLogo: { width: 194, height: 59 },
  brandLogoCompact: { width: 142, height: 43 },
  brandLogoHome: { width: '100%', height: 74 },
  formIntro: { paddingTop: 28, paddingBottom: 24 },
  heading: { color: theme.colors.primary, fontSize: 30, lineHeight: 36, fontWeight: '800', letterSpacing: -0.7 },
  subtitle: { color: theme.colors.textMuted, fontSize: 15, lineHeight: 22, marginTop: 8 },
  form: { gap: 17, paddingBottom: 24 },
  fieldWrap: { gap: 8 },
  fieldLabel: { color: theme.colors.primary, fontSize: 13, fontWeight: '700' },
  input: { minHeight: 54, borderWidth: 1, borderColor: theme.colors.border, borderRadius: theme.radius.medium, backgroundColor: theme.colors.surface, color: theme.colors.text, paddingHorizontal: 16, fontSize: 15 },
  inputError: { borderColor: theme.colors.danger },
  errorText: { color: theme.colors.danger, fontSize: 12, lineHeight: 17 },
  phoneInput: { minHeight: 54, flexDirection: 'row', alignItems: 'center', borderWidth: 1, borderColor: theme.colors.border, borderRadius: theme.radius.medium, backgroundColor: theme.colors.surface, paddingHorizontal: 15 },
  phonePrefix: { color: theme.colors.primary, fontWeight: '700', fontSize: 15 },
  phoneDivider: { width: 1, height: 23, backgroundColor: theme.colors.border, marginHorizontal: 13 },
  phoneTextInput: { flex: 1, color: theme.colors.text, fontSize: 15, paddingVertical: 12 },
  passwordInput: { minHeight: 54, flexDirection: 'row', alignItems: 'center', borderWidth: 1, borderColor: theme.colors.border, borderRadius: theme.radius.medium, backgroundColor: theme.colors.surface, paddingLeft: 16, paddingRight: 14 },
  passwordTextInput: { flex: 1, color: theme.colors.text, fontSize: 15, paddingVertical: 12 },
  eyeButton: { width: 38, height: 40, alignItems: 'center', justifyContent: 'center' },
  eyeShape: { width: 21, height: 14, borderWidth: 1.7, borderColor: theme.colors.textMuted, borderRadius: 12, alignItems: 'center', justifyContent: 'center' },
  eyePupil: { width: 6, height: 6, borderRadius: 3, backgroundColor: theme.colors.textMuted },
  eyeSlash: { position: 'absolute', width: 25, height: 2, backgroundColor: theme.colors.textMuted, transform: [{ rotate: '-42deg' }] },
  linkWrap: { alignSelf: 'flex-start', paddingVertical: 3 },
  linkCentered: { alignSelf: 'center' },
  linkRight: { alignSelf: 'flex-end' },
  linkText: { color: theme.colors.primary, fontWeight: '700', fontSize: 13 },
  switchPrompt: { color: theme.colors.textMuted, textAlign: 'center', fontSize: 13, marginTop: 4, marginBottom: -12 },
  checkboxRow: { flexDirection: 'row', alignItems: 'flex-start', gap: 10, paddingVertical: 3 },
  checkbox: { width: 21, height: 21, borderRadius: 6, borderWidth: 1.5, borderColor: '#A9B6C5', backgroundColor: theme.colors.surface, alignItems: 'center', justifyContent: 'center' },
  checkboxChecked: { borderColor: theme.colors.accent, backgroundColor: theme.colors.accent },
  checkmark: { color: '#FFFFFF', fontWeight: '900', fontSize: 13 },
  termsText: { flex: 1, color: theme.colors.textMuted, fontSize: 12, lineHeight: 18 },
  note: { backgroundColor: theme.colors.primarySoft, borderRadius: theme.radius.medium, padding: 14, gap: 4 },
  noteTitle: { color: theme.colors.primary, fontSize: 12, fontWeight: '800' },
  noteText: { color: theme.colors.textMuted, fontSize: 12, lineHeight: 18 },
  welcomeSafeArea: { flex: 1, backgroundColor: '#101010' },
  homeBackgroundImage: { resizeMode: 'cover' },
  homeImageShade: { ...StyleSheet.absoluteFill, backgroundColor: 'rgba(0,0,0,0.10)' },
  homeContent: { flex: 1, justifyContent: 'space-between' },
  homeTop: { paddingHorizontal: 16, paddingTop: 31, alignItems: 'center' },
  homeLogoCard: { width: '82%', maxWidth: 290, minHeight: 68, paddingHorizontal: 12, paddingVertical: 4, backgroundColor: 'rgba(255,255,255,0.94)', borderRadius: 14, alignItems: 'center', justifyContent: 'center' },
  heroHeading: { marginHorizontal: 18, marginTop: 8, alignSelf: 'flex-start', maxWidth: 360, backgroundColor: 'rgba(255,255,255,0.20)', borderRadius: 10, paddingHorizontal: 7, paddingVertical: 5 },
  locationTag: { flexDirection: 'row', alignItems: 'center', gap: 7, marginBottom: 8 },
  locationDot: { width: 6, height: 6, borderRadius: 3, backgroundColor: theme.colors.accent },
  locationTagText: { color: theme.colors.accent, fontSize: 9, fontWeight: '900', letterSpacing: 1.2 },
  welcomeTitle: { color: '#171717', fontSize: 27, lineHeight: 31, fontWeight: '600', letterSpacing: -0.8, maxWidth: 360, textShadowColor: 'rgba(255,255,255,0.75)', textShadowOffset: { width: 0, height: 1 }, textShadowRadius: 5 },
  welcomeTitleAccent: { color: theme.colors.accent, textShadowColor: 'rgba(255,255,255,0.8)', textShadowOffset: { width: 0, height: 1 }, textShadowRadius: 4 },
  welcomeDescription: { color: '#353535', fontSize: 13, lineHeight: 19, marginTop: 8, maxWidth: 330 },
  homeBottomPanel: { backgroundColor: 'rgba(13,13,13,0.76)', borderTopLeftRadius: 24, borderTopRightRadius: 24, paddingTop: 7, paddingBottom: 14 },
  homeFeatureDock: { minHeight: 78, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', paddingHorizontal: 8 },
  featureItem: { flex: 1, minHeight: 70, flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 3 },
  featureIcon: { color: '#FFFFFF', fontSize: 18, fontWeight: '700' },
  featureIconWrap: { width: 32, height: 32, alignItems: 'center', justifyContent: 'center' },
  featureText: { minHeight: 28, color: '#FFFFFF', fontSize: 10, lineHeight: 14, fontWeight: '600', flexShrink: 1, textAlign: 'center', includeFontPadding: false },
  featureDivider: { height: 30, width: 1, backgroundColor: 'rgba(255,255,255,0.3)' },
  welcomeActions: { gap: 10, paddingHorizontal: 22, paddingTop: 7 },
  outlineButton: { minHeight: 54, borderRadius: theme.radius.medium, borderColor: theme.colors.border, borderWidth: 1, alignItems: 'center', justifyContent: 'center', backgroundColor: theme.colors.surface },
  outlineButtonText: { color: theme.colors.primary, fontSize: 16, fontWeight: '700' },
  outlineButtonOnDark: { minHeight: 50, borderRadius: theme.radius.medium, borderColor: 'rgba(255,255,255,0.72)', borderWidth: 1, alignItems: 'center', justifyContent: 'center', backgroundColor: 'transparent' },
  outlineButtonOnDarkText: { color: '#FFFFFF', fontSize: 15, fontWeight: '700' },
  providerLink: { minHeight: 38, flexDirection: 'row', justifyContent: 'center', alignItems: 'center', gap: 7 },
  providerLinkText: { color: '#FFFFFF', fontSize: 12, fontWeight: '600' },
  providerArrow: { color: theme.colors.accent, fontSize: 22, lineHeight: 24 },
  choiceCard: { minHeight: 112, flexDirection: 'row', alignItems: 'center', gap: 12, borderWidth: 1, borderColor: theme.colors.border, borderRadius: theme.radius.medium, backgroundColor: theme.colors.surface, padding: 15 },
  choiceIcon: { width: 42, height: 42, borderRadius: 13, alignItems: 'center', justifyContent: 'center', backgroundColor: theme.colors.primarySoft },
  choiceIconText: { color: theme.colors.primary, fontSize: 22, fontWeight: '800' },
  choiceIconAccent: { backgroundColor: theme.colors.accentSoft },
  choiceIconAccentText: { color: theme.colors.accent },
  choiceCopy: { flex: 1, gap: 4 },
  choiceEyebrow: { color: theme.colors.accent, fontSize: 9, fontWeight: '900', letterSpacing: 0.7 },
  choiceTitle: { color: theme.colors.primary, fontSize: 15, fontWeight: '800' },
  choiceDescription: { color: theme.colors.textMuted, fontSize: 11, lineHeight: 16 },
  choiceArrow: { color: theme.colors.textMuted, fontSize: 25 },
  stepHeader: { gap: 6, marginBottom: 4 },
  stepLabel: { color: theme.colors.accent, fontSize: 10, fontWeight: '900', letterSpacing: 1.1 },
  stepTitle: { color: theme.colors.primary, fontSize: 18, fontWeight: '800' },
  progressTrack: { height: 5, backgroundColor: theme.colors.primarySoft, borderRadius: 3, overflow: 'hidden', marginTop: 5 },
  progressFill: { height: '100%', backgroundColor: theme.colors.accent, borderRadius: 3 },
  sectionCopy: { color: theme.colors.textMuted, fontSize: 13, lineHeight: 19 },
  locationHint: { flexDirection: 'row', alignItems: 'center', gap: 9, backgroundColor: theme.colors.accentSoft, borderRadius: theme.radius.small, padding: 12 },
  locationHintIcon: { color: theme.colors.accent, fontSize: 19, fontWeight: '800' },
  locationHintText: { flex: 1, color: theme.colors.primary, fontSize: 11, lineHeight: 16 },
  documentRow: { minHeight: 68, flexDirection: 'row', alignItems: 'center', gap: 12, borderWidth: 1, borderColor: theme.colors.border, borderRadius: theme.radius.medium, backgroundColor: theme.colors.surface, paddingHorizontal: 12 },
  documentIcon: { width: 40, height: 40, borderRadius: 12, backgroundColor: theme.colors.primarySoft, alignItems: 'center', justifyContent: 'center' },
  documentIconText: { color: theme.colors.primary, fontSize: 20 },
  documentCopy: { flex: 1, gap: 3 },
  documentTitle: { color: theme.colors.primary, fontSize: 12, fontWeight: '700' },
  documentStatus: { color: theme.colors.textMuted, fontSize: 10 },
  documentArrow: { color: theme.colors.textMuted, fontSize: 24 },
  serviceCard: { borderRadius: theme.radius.medium, borderWidth: 1, borderColor: theme.colors.border, backgroundColor: theme.colors.surface, padding: 12, gap: 10 },
  serviceCardSelected: { borderColor: theme.colors.accent, backgroundColor: '#FFFCFA' },
  serviceSelect: { minHeight: 30, flexDirection: 'row', alignItems: 'center', gap: 10 },
  serviceName: { color: theme.colors.primary, fontWeight: '700', fontSize: 13 },
  priceInputWrap: { flexDirection: 'row', alignItems: 'center', gap: 5, borderTopWidth: 1, borderTopColor: theme.colors.border, paddingTop: 8 },
  priceStepper: { width: 30, height: 32, borderRadius: 8, backgroundColor: theme.colors.primarySoft, alignItems: 'center', justifyContent: 'center' },
  priceStepperText: { color: theme.colors.primary, fontSize: 18, fontWeight: '800' },
  priceCurrency: { color: theme.colors.textMuted, fontWeight: '700', fontSize: 13 },
  priceInput: { flex: 1, color: theme.colors.text, fontSize: 13, paddingVertical: 5 },
  summaryCard: { backgroundColor: theme.colors.surface, borderRadius: theme.radius.medium, borderWidth: 1, borderColor: theme.colors.border, padding: 15, gap: 14 },
  summaryRow: { gap: 4 },
  summaryLabel: { color: theme.colors.textMuted, fontSize: 10, fontWeight: '700', textTransform: 'uppercase', letterSpacing: 0.6 },
  summaryValue: { color: theme.colors.primary, fontSize: 13, fontWeight: '600' },
  sentTo: { backgroundColor: theme.colors.primarySoft, borderRadius: theme.radius.medium, padding: 16, gap: 5 },
  sentToLabel: { color: theme.colors.textMuted, fontSize: 11, fontWeight: '600' },
  sentToPhone: { color: theme.colors.primary, fontSize: 17, fontWeight: '800' },
  infoCard: { backgroundColor: theme.colors.accentSoft, borderRadius: theme.radius.medium, padding: 14 },
  infoCardText: { color: theme.colors.primary, fontSize: 12, lineHeight: 18 },
});
