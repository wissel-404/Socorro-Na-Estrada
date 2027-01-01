import React, { useState } from 'react';
import { Alert, Modal, Pressable, SafeAreaView, ScrollView, StyleSheet, Text, TextInput, View } from 'react-native';
import type { NativeStackNavigationProp, NativeStackScreenProps } from '@react-navigation/native-stack';
import { SvgXml } from 'react-native-svg';
import { PrimaryButton } from '../components/PrimaryButton';
import { theme } from '../constants/theme';
import { svgIcons } from '../assets/svgIcons';
import type { RootStackParamList } from '../navigation/RootNavigator';
import { requestStatuses, useRequests, type RequestStatusIndex } from '../contexts/RequestContext';
import { getEligibleProviders, getProvider, getRequestPrice, formatKwanzas } from '../services/providers';
import type { Coordinates } from '../hooks/useCurrentLocation';
import { useVehicles } from '../contexts/VehicleContext';

export type RequestDraft = {
  problems: string[];
  description?: string;
  answers?: Record<string, string>;
  address: string;
  reference: string;
  coordinates?: Coordinates;
  locationSource?: 'gps' | 'manual';
  vehicle: { make: string; model: string; plate: string; year: string; color: string; kind: string };
};
type Nav = NativeStackNavigationProp<RootStackParamList>;
type Screen<T extends keyof RootStackParamList> = NativeStackScreenProps<RootStackParamList, T>;

function FlowShell({ title, children, navigation, back }: { title: string; children: React.ReactNode; navigation: Nav; back?: () => void }) {
  return <><SafeAreaView style={f.safe}><View style={f.header}><Pressable accessibilityRole="button" accessibilityLabel="Voltar" onPress={back ?? (() => navigation.goBack())} style={f.back}><SvgXml xml={svgIcons['back arrow black']} width={17} height={17} /></Pressable><Text numberOfLines={1} style={f.headerTitle}>{title}</Text><View style={f.side} /></View><ScrollView contentContainerStyle={f.content} keyboardShouldPersistTaps="handled">{children}</ScrollView></SafeAreaView><View style={f.bottom}>{([['Início', 'ClientHome', 'round-home', 'round-home-grey'], ['Veículos', 'Vehicles', 'vehicle-car-24-filled-red', 'vehicle-car-24-filled'], ['Histórico', 'History', 'history-red', 'history'], ['Perfil', 'CustomerProfile', 'account-red', 'account']] as const).map(([label, route, activeIcon, inactiveIcon]) => <Pressable key={label} onPress={() => navigation.navigate(route as never)} style={f.navItem}><SvgXml xml={svgIcons[inactiveIcon]} width={19} height={19} /><Text style={f.navLabel}>{label}</Text></Pressable>)}</View></>;
}
function Label({ children }: { children: React.ReactNode }) { return <Text style={f.label}>{children}</Text>; }
function InfoCard({ children }: { children: React.ReactNode }) { return <View style={f.card}>{children}</View>; }
function ActionLink({ label, onPress }: { label: string; onPress: () => void }) { return <Pressable onPress={onPress} style={f.actionLink}><Text style={f.actionLinkText}>{label}</Text><Text style={f.redArrow}>›</Text></Pressable>; }

export function ProviderSelectionScreen({ navigation, route }: Screen<'ProviderSelection'>) {
  const request = route.params.request;
  const [sort, setSort] = useState<'Tudo' | 'Preço' | 'Rapidez' | 'Avaliação'>('Tudo');
  const eligible = getEligibleProviders(request.problems);
  const sorted = [...eligible].sort((a, b) => {
    if (sort === 'Preço') return (getRequestPrice(a, request.problems).amount ?? Number.POSITIVE_INFINITY) - (getRequestPrice(b, request.problems).amount ?? Number.POSITIVE_INFINITY);
    if (sort === 'Rapidez') return (a.etaMinutes ?? Number.POSITIVE_INFINITY) - (b.etaMinutes ?? Number.POSITIVE_INFINITY);
    if (sort === 'Avaliação') return (b.rating ?? Number.NEGATIVE_INFINITY) - (a.rating ?? Number.NEGATIVE_INFINITY);
    return 0;
  });
  const priceLabel = (provider: ReturnType<typeof getProvider>) => {
    const price = getRequestPrice(provider, request.problems);
    if (price.mode === 'fixed' && price.amount !== undefined) return `Preço fixo: ${formatKwanzas(price.amount)}`;
    if (price.mode === 'estimate' && price.amount !== undefined) return `Estimativa: ${formatKwanzas(price.amount)}`;
    return 'Preço definido após avaliação do problema no local.';
  };
  return <FlowShell title="Prestadores disponíveis" navigation={navigation}><Text style={f.subtitle}>Prestadores que podem atender os serviços seleccionados.</Text><Label>ORDENAR POR</Label><ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={f.chips}>{(['Tudo', 'Preço', 'Rapidez', 'Avaliação'] as const).map((item) => <Pressable key={item} accessibilityRole="button" accessibilityState={{ selected: sort === item }} onPress={() => setSort(item)} style={[f.chip, sort === item && f.chipActive]}><Text style={[f.chipText, sort === item && f.chipTextActive]}>{item}</Text></Pressable>)}</ScrollView>{sorted.length === 0 ? <InfoCard><Text style={f.cardTitle}>Não encontrámos prestadores elegíveis.</Text><Text style={f.muted}>Podes rever os serviços ou tentar novamente mais tarde.</Text><Pressable style={f.outline} onPress={() => navigation.goBack()}><Text style={f.outlineText}>Alterar pedido</Text></Pressable></InfoCard> : sorted.map((provider) => <InfoCard key={provider.id}><View style={f.providerHead}><View style={f.companyMark}><SvgXml xml={svgIcons['picture-filled']} width={23} height={23} /></View><View style={f.grow}><Text style={f.cardTitle}>{provider.name}</Text><Text style={f.muted}>{provider.reviewCount === undefined ? 'Ainda sem avaliações' : `★ ${provider.rating?.toFixed(1)} · ${provider.reviewCount} avaliações`}</Text></View><View style={f.available}><View style={f.availableDot} /><Text style={f.availableText}>Disponível</Text></View></View><View style={f.twoCols}><Text style={f.muted}>Distância  <Text style={f.value}>{provider.distanceKm === undefined ? 'A calcular' : `${provider.distanceKm.toFixed(1)} km`}</Text></Text><Text style={f.muted}>Chegada  <Text style={f.value}>{provider.etaMinutes === undefined ? 'Após atribuição' : `${provider.etaMinutes} min`}</Text></Text></View><Text style={f.value}>{priceLabel(provider)}</Text><View style={f.tags}>{provider.services.map((service) => <Text key={service} style={f.tag}>{service}</Text>)}</View><PrimaryButton label="Selecionar empresa" onPress={() => navigation.navigate('RequestSummary', { request, providerId: provider.id, replaceRequestId: route.params.replaceRequestId })} /></InfoCard>)}</FlowShell>;
}
function CompareLine({ label, value }: { label: string; value: string }) { return <View style={f.compareLine}><Text style={f.muted}>{label}</Text><Text style={[f.value, f.compareValue]}>{value}</Text></View>; }

export function RequestSummaryScreen({ navigation, route }: Screen<'RequestSummary'>) {
  const { request, providerId, replaceRequestId } = route.params;
  const provider = getProvider(providerId);
  const { activeRequest, createRequest, changeProvider } = useRequests();
  const [requestId] = useState(() => `HAW-${new Date().getFullYear()}-${Date.now().toString().slice(-6)}`);
  const [submitted, setSubmitted] = useState(false);
  const finishNavigation = (trackRequest: boolean) => {
    setSubmitted(false);
    if (trackRequest) {
      navigation.reset({ index: 1, routes: [
        { name: 'ClientHome' },
        { name: 'Tracking', params: { request, providerId, requestId: replaceRequestId ?? requestId } },
      ] });
    } else {
      navigation.reset({ index: 0, routes: [{ name: 'ClientHome' }] });
    }
  };
  const confirmRequest = () => {
    if (replaceRequestId && activeRequest?.requestId === replaceRequestId) {
      changeProvider(replaceRequestId, providerId, provider.name);
      setSubmitted(true);
      return;
    }
    if (activeRequest) {
      Alert.alert('Já existe um pedido em curso', 'Acompanha ou cancela o pedido actual antes de criar outro.');
      return;
    }
    createRequest({ requestId, request, providerId, providerName: provider.name });
    setSubmitted(true);
  };
  return (
    <>
      <FlowShell title="Confirma o teu pedido" navigation={navigation}>
        <Text style={f.subtitle}>Verifica se todas as informações estão correctas.</Text>
        <InfoCard><View style={f.sectionHead}><Text style={f.sectionTitle}>Veículo</Text><Pressable onPress={() => navigation.navigate('EditRequest', { request, providerId, requestId, editSection: 'vehicle' })}><Text style={f.actionLinkText}>Editar</Text></Pressable></View><Text style={f.cardTitle}>{request.vehicle.make} {request.vehicle.model}</Text><Text style={f.muted}>{request.vehicle.plate} · {request.vehicle.kind}</Text></InfoCard>
        <InfoCard><View style={f.sectionHead}><Text style={f.sectionTitle}>Problema</Text><Pressable onPress={() => navigation.navigate('EditRequest', { request, providerId, requestId, editSection: 'problem' })}><Text style={f.actionLinkText}>Editar</Text></Pressable></View><Text style={f.value}>{request.problems.join(', ')}</Text>{request.description ? <Text style={f.muted}>{request.description}</Text> : null}{request.answers && Object.keys(request.answers).length ? <Text style={f.muted}>Respostas ao diagnóstico: {Object.values(request.answers).join(' · ')}</Text> : null}</InfoCard>
        <InfoCard><View style={f.sectionHead}><Text style={f.sectionTitle}>Localização</Text><Pressable onPress={() => navigation.navigate('EditRequest', { request, providerId, requestId, editSection: 'location' })}><Text style={f.actionLinkText}>Editar</Text></Pressable></View><Text style={f.value}>{request.address}</Text>{request.reference ? <Text style={f.muted}>Referência: {request.reference}</Text> : null}{request.coordinates ? <Text style={f.muted}>Localização GPS confirmada</Text> : null}</InfoCard>
        <InfoCard><View style={f.sectionHead}><Text style={f.sectionTitle}>Prestador</Text><Pressable onPress={() => navigation.navigate('ProviderSelection', { request })}><Text style={f.actionLinkText}>Alterar</Text></Pressable></View><Text style={f.cardTitle}>{provider.name}</Text><Text style={f.muted}>{provider.reviewCount === undefined ? 'Ainda sem avaliações' : `★ ${provider.rating?.toFixed(1)} · ${provider.reviewCount} avaliações`}</Text><Text style={f.value}>{(() => { const price = getRequestPrice(provider, request.problems); return price.mode === 'fixed' && price.amount !== undefined ? `Preço fixo configurado: ${formatKwanzas(price.amount)}` : price.mode === 'estimate' && price.amount !== undefined ? `Estimativa configurada: ${formatKwanzas(price.amount)}` : 'O prestador informa o valor depois de avaliar o problema no local, antes de iniciar a reparação.'; })()}</Text></InfoCard>
        <Text style={f.notice}>Qualquer custo adicional deverá ser apresentado antes e aceite por ti. Nenhuma reparação começa sem a tua aprovação do orçamento.</Text>
        <PrimaryButton label="Confirmar pedido" onPress={confirmRequest} />
      </FlowShell>
      <Modal visible={submitted} transparent animationType="fade" onRequestClose={() => finishNavigation(false)}>
        <View style={successUi.overlay}>
          <View style={successUi.card}>
            <View style={successUi.icon}><Text style={successUi.check}>✓</Text></View>
            <Text style={successUi.title}>{replaceRequestId ? 'Prestador alterado' : 'Pedido enviado com sucesso!'}</Text>
            <Text style={successUi.copy}>{replaceRequestId ? 'O pedido mantém os dados anteriores e foi encaminhado para a nova empresa.' : 'A tua solicitação foi recebida e está a ser encaminhada para a empresa seleccionada.'}</Text>
            <InfoCard><Text style={f.sectionTitle}>{provider.name}</Text><Text style={f.status}>Em processamento</Text><Text style={f.muted}>A aguardar atribuição de um prestador.</Text></InfoCard>
            <View style={successUi.full}><PrimaryButton label="Acompanhar assistência" onPress={() => finishNavigation(true)} /></View>
            <Pressable onPress={() => finishNavigation(false)}><Text style={f.actionLinkText}>Voltar ao início</Text></Pressable>
          </View>
        </View>
      </Modal>
    </>
  );
}

export function TrackingScreen({ navigation, route }: Screen<'Tracking'>) {
  const { request, providerId, requestId } = route.params;
  const provider = getProvider(providerId);
  const { activeRequest, cancelRequest } = useRequests();
  const [cancelled, setCancelled] = useState(false);
  const statusIndex = activeRequest?.requestId === requestId ? activeRequest.statusIndex : 1;
  const assignedWorker = provider.assignedWorker;
  const cancel = () => {
    cancelRequest(requestId);
    setCancelled(true);
  };
  return (
    <FlowShell title="Acompanhar assistência" navigation={navigation}>
      <View style={f.map}><SvgXml xml={svgIcons['location-alt-2-filled']} width={30} height={30} /><Text style={f.cardTitle}>{request.address}</Text>{activeRequest?.providerLocation ? <Text style={f.muted}>Última posição partilhada: {activeRequest.providerLocation.latitude.toFixed(5)}, {activeRequest.providerLocation.longitude.toFixed(5)} · {new Date(activeRequest.providerLocation.recordedAt).toLocaleTimeString('pt-PT')}</Text> : <Text style={f.muted}>A localização do prestador será apresentada quando estiver disponível.</Text>}{activeRequest?.etaMinutes !== undefined ? <Text style={f.value}>Chegada estimada: {activeRequest.etaMinutes} min</Text> : <Text style={f.muted}>Tempo estimado ainda indisponível.</Text>}</View>
      <InfoCard><Text style={f.sectionTitle}>{cancelled ? 'Pedido cancelado' : requestStatuses[statusIndex]}</Text><Text style={f.muted}>{cancelled ? 'Este pedido foi cancelado. Já podes iniciar outra solicitação na página inicial.' : statusIndex < 2 ? 'A solicitação foi recebida e aguarda confirmação do prestador.' : 'O estado foi actualizado pelo prestador.'}</Text><Text style={f.timelineIndex}>Estado {statusIndex + 1} de {requestStatuses.length}</Text><View style={f.timeline}>{requestStatuses.map((state, index) => <View key={state} style={f.timelineRow}><View style={[f.timelineDot, index <= statusIndex && !cancelled && f.timelineDotActive]} />{index < requestStatuses.length - 1 ? <View style={[f.timelineRule, index < statusIndex && !cancelled && f.timelineRuleActive]} /> : null}<View style={f.timelineCopy}><Text style={[f.timelineTitle, index === statusIndex && !cancelled && f.timelineTitleActive]}>{state}</Text></View></View>)}</View></InfoCard>
      <InfoCard><Text style={f.sectionTitle}>Prestador de serviço</Text><Text style={f.cardTitle}>{activeRequest?.assignedProvider?.name ?? assignedWorker ?? 'Ainda não atribuído'}</Text><Text style={f.muted}>{activeRequest?.assignedProvider?.specialty ?? provider.name}</Text>{activeRequest?.assignedProvider?.phone ? <Text style={f.value}>{activeRequest.assignedProvider.phone}</Text> : null}</InfoCard>
        {!cancelled ? <ActionLink label={activeRequest?.qrValidatedAt ? 'Confirmar conclusão do serviço' : 'Validar atendimento por QR Code'} onPress={() => activeRequest?.qrValidatedAt ? navigation.navigate('ServiceCompletion', { requestId }) : navigation.navigate('QrValidation', { requestId })} /> : null}
      <InfoCard><Text style={f.sectionTitle}>Detalhes do pedido</Text><Text style={f.value}>Localização: {request.address}{request.reference ? ` · ${request.reference}` : ''}</Text><Text style={f.value}>Veículo: {request.vehicle.make} {request.vehicle.model} · {request.vehicle.plate}</Text><Text style={f.value}>Problema/pedido: {request.problems.join(', ')}</Text><Text style={f.value}>Serviço: {activeRequest?.budget?.recommendedService ?? request.problems.join(', ')}</Text>{request.description ? <Text style={f.muted}>Descrição: {request.description}</Text> : null}<Text style={f.muted}>Pedido registado: {new Date(activeRequest?.createdAt ?? Date.now()).toLocaleString('pt-PT')}</Text><Text style={f.muted}>Última actualização: {new Date(activeRequest?.updatedAt ?? activeRequest?.createdAt ?? Date.now()).toLocaleString('pt-PT')}</Text></InfoCard>
      {activeRequest?.requestId === requestId && activeRequest.budgetDecisionMessage ? <InfoCard><Text style={f.sectionTitle}>Orçamento rejeitado</Text><Text style={f.muted}>{activeRequest.budgetDecisionMessage}</Text></InfoCard> : null}
      {activeRequest?.budget ? <InfoCard><Text style={f.sectionTitle}>Orçamento · {activeRequest.budget.status}</Text><ActionLink label="Consultar orçamento" onPress={() => navigation.navigate('Budget', { requestId, providerId, status: activeRequest.budget?.status })} /></InfoCard> : null}
      {!cancelled && statusIndex < 2 ? <ActionLink label="Alterar prestador" onPress={() => navigation.navigate('ProviderSelection', { request, replaceRequestId: requestId })} /> : null}
      {!cancelled && statusIndex < 4 ? <ActionLink label="Alterar pedido" onPress={() => navigation.navigate('EditRequest', { request, providerId, requestId, editSection: 'all' })} /> : null}
      {!cancelled && statusIndex < 4 ? <Pressable style={f.outline} onPress={() => Alert.alert('Cancelar pedido?', 'Queres cancelar este pedido?', [{ text: 'Manter pedido', style: 'cancel' }, { text: 'Cancelar pedido', style: 'destructive', onPress: cancel }])}><Text style={f.remove}>Cancelar pedido</Text></Pressable> : null}
      {!cancelled && statusIndex === 6 ? <Pressable style={f.outline} onPress={() => Alert.alert('Avaliar atendimento', 'A avaliação será ligada ao serviço de avaliações do backend.')}><Text style={f.outlineText}>Avaliar prestador de serviço</Text></Pressable> : null}
    </FlowShell>
  );
}

export function EditRequestScreen({ navigation, route }: Screen<'EditRequest'>) {
  const { request, providerId, requestId } = route.params;
  const editSection = route.params.editSection ?? 'all';
  const allowLocation = editSection === 'location' || editSection === 'all';
  const allowVehicle = editSection === 'vehicle' || editSection === 'all';
  const allowProblem = editSection === 'problem' || editSection === 'all';
  const { updateRequest } = useRequests();
  const { vehicles } = useVehicles();
  const [address, setAddress] = useState(request.address);
  const [reference, setReference] = useState(request.reference);
  const [description, setDescription] = useState(request.description ?? '');
  const [problems, setProblems] = useState(request.problems);
  const [vehiclePlate, setVehiclePlate] = useState(request.vehicle.plate);
  const options = ['Pneu furado', 'Bateria descarregada', 'Avaria mecânica', 'Problema eléctrico', 'Reboque', 'Falta de combustível', 'Não sei identificar'];
  const toggle = (problem: string) => setProblems((current) => current.includes(problem) ? current.filter((item) => item !== problem) : [...current, problem]);
  const selectedVehicle = vehicles.find((vehicle) => vehicle.plate === vehiclePlate) ?? vehicles[0];
  const save = () => {
    if (allowLocation && !address.trim()) { Alert.alert('Localização necessária', 'Indica o local do atendimento.'); return; }
    if (allowProblem && !problems.length) { Alert.alert('Problema necessário', 'Selecciona pelo menos uma categoria.'); return; }
    if (allowVehicle && !selectedVehicle) { Alert.alert('Veículo necessário', 'Selecciona um veículo dos teus veículos guardados.'); return; }
    const locationChanged = allowLocation && address.trim() !== request.address;
    const changes: Partial<RequestDraft> = {
      ...(allowLocation ? { address: address.trim(), reference, ...(locationChanged ? { coordinates: undefined, locationSource: 'manual' as const } : {}) } : {}),
      ...(allowProblem ? { problems, description } : {}),
      ...(allowVehicle && selectedVehicle ? { vehicle: { make: selectedVehicle.make, model: selectedVehicle.model, plate: selectedVehicle.plate, year: selectedVehicle.year, color: selectedVehicle.color, kind: selectedVehicle.kind } } : {}),
    };
    const next: RequestDraft = { ...request, ...changes };
    Alert.alert('Rever alterações', 'Só serão guardadas as informações desta secção. Qualquer alteração de preço será apresentada para aprovação.', [
      { text: 'Continuar a editar', style: 'cancel' },
      { text: 'Guardar alterações', onPress: () => { updateRequest(requestId, changes); navigation.navigate('Tracking', { request: next, providerId, requestId }); } },
    ]);
  };
  const title = editSection === 'location' ? 'Alterar localização' : editSection === 'vehicle' ? 'Seleccionar veículo' : editSection === 'problem' ? 'Alterar problema' : 'Alterar pedido';
  return <FlowShell title={title} navigation={navigation}>
    <Text style={f.subtitle}>Pedido {requestId}</Text>
    {allowLocation ? <InfoCard><Label>LOCALIZAÇÃO</Label><View style={f.map}><SvgXml xml={svgIcons['location-alt-2-filled']} width={28} height={28} /><Text style={f.cardTitle}>{address || 'Localização do atendimento'}</Text><Text style={f.muted}>A pré-visualização do mapa fica nesta secção, antes dos campos de edição.</Text></View><Text style={f.fieldLabel}>Endereço ou localização</Text><TextInput accessibilityLabel="Localização" value={address} onChangeText={setAddress} style={f.input} placeholder="Endereço" /><Text style={f.fieldLabel}>Ponto de referência (opcional)</Text><TextInput accessibilityLabel="Ponto de referência" value={reference} onChangeText={setReference} style={f.input} placeholder="Ponto de referência" /></InfoCard> : null}
    {allowVehicle ? <InfoCard><Label>VEÍCULO ASSOCIADO</Label>{vehicles.length > 1 ? vehicles.map((vehicle) => <Pressable key={vehicle.plate} onPress={() => setVehiclePlate(vehicle.plate)} style={f.checkRow}><View style={[f.checkbox, vehiclePlate === vehicle.plate && f.checkboxActive]}>{vehiclePlate === vehicle.plate ? <Text style={f.checkboxText}>✓</Text> : null}</View><View style={f.grow}><Text style={f.value}>{vehicle.make} {vehicle.model}</Text><Text style={f.muted}>{vehicle.plate} · {vehicle.year} · {vehicle.color} · {vehicle.kind}</Text></View></Pressable>) : <><Text style={f.value}>{selectedVehicle ? `${selectedVehicle.make} ${selectedVehicle.model} · ${selectedVehicle.plate}` : `${request.vehicle.make} ${request.vehicle.model} · ${request.vehicle.plate}`}</Text><Text style={f.muted}>Este é o único veículo guardado. Para alterar os dados, vai a Os meus veículos.</Text></>}</InfoCard> : null}
    {allowProblem ? <InfoCard><Label>PROBLEMAS REPORTADOS</Label>{options.map((problem) => <Pressable key={problem} onPress={() => toggle(problem)} style={f.checkRow}><View style={[f.checkbox, problems.includes(problem) && f.checkboxActive]}>{problems.includes(problem) ? <Text style={f.checkboxText}>✓</Text> : null}</View><Text style={f.value}>{problem}</Text></Pressable>)}<Text style={f.fieldLabel}>Descrição complementar</Text><TextInput multiline value={description} onChangeText={setDescription} style={[f.input, f.multiline]} placeholder="Descreve o problema" /></InfoCard> : null}
    <PrimaryButton label={editSection === 'location' ? 'Guardar localização' : editSection === 'vehicle' ? 'Aplicar veículo' : 'Guardar alterações'} onPress={save} />
    <Pressable style={f.outline} onPress={() => navigation.goBack()}><Text style={f.outlineText}>Cancelar</Text></Pressable>
  </FlowShell>;
}

const money = (value: number) => `${value.toLocaleString('pt-PT', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} Kz`;
export function BudgetScreen({ navigation, route }: Screen<'Budget'>) {
  const { activeRequest, setBudgetStatus } = useRequests();
  const budget = activeRequest?.requestId === route.params.requestId ? activeRequest.budget : undefined;
  const status = budget?.status ?? (activeRequest?.requestId === route.params.requestId ? activeRequest.budgetStatus : undefined);
  const provider = getProvider(route.params.providerId);
  const decide = (next: 'Aprovado' | 'Rejeitado') => Alert.alert(next === 'Aprovado' ? 'Aprovar orçamento?' : 'Rejeitar orçamento?', next === 'Aprovado' ? 'Confirmas que pretendes avançar com o serviço pelo valor apresentado?' : 'Queres rejeitar este orçamento?', [{ text: 'Voltar', style: 'cancel' }, { text: next === 'Aprovado' ? 'Aprovar' : 'Rejeitar', style: next === 'Rejeitado' ? 'destructive' : 'default', onPress: () => setBudgetStatus(route.params.requestId, next) }]);
  return <FlowShell title="Orçamento do atendimento" navigation={navigation}><Text style={f.subtitle}>Pedido {route.params.requestId}</Text>{!budget ? <InfoCard><Text style={f.cardTitle}>Ainda não foi apresentado um orçamento</Text><Text style={f.muted}>Quando o prestador enviar o diagnóstico e os custos, poderás rever e decidir aqui.</Text><Text style={f.muted}>{provider.name}</Text></InfoCard> : <><InfoCard><Label>DIAGNÓSTICO</Label><Text style={f.value}>{budget.diagnosis}</Text><Label>SERVIÇO RECOMENDADO</Label><Text style={f.value}>{budget.recommendedService}</Text></InfoCard><InfoCard><Label>DISCRIMINAÇÃO DOS CUSTOS</Label>{budget.items.map((item, index) => <View key={`${item.name}-${index}`} style={f.budgetRow}><View style={f.grow}><Text style={f.value}>{item.name}</Text><Text style={f.muted}>{item.quantity} × {money(item.unitPrice)}</Text></View><Text style={f.value}>{money(item.quantity * item.unitPrice)}</Text></View>)}{budget.serviceSubtotal !== undefined ? <CompareLine label="Mão-de-obra" value={money(budget.serviceSubtotal)} /> : null}{budget.materialsSubtotal !== undefined ? <CompareLine label="Peças e materiais" value={money(budget.materialsSubtotal)} /> : null}{budget.travelSubtotal !== undefined ? <CompareLine label="Deslocação" value={money(budget.travelSubtotal)} /> : null}<View style={f.total}><Text style={f.sectionTitle}>Total</Text><Text style={f.totalValue}>{money(budget.total)}</Text></View></InfoCard><InfoCard><Text style={f.value}>Emitido: {new Date(budget.issuedAt).toLocaleString('pt-PT')}</Text>{budget.validUntil ? <Text style={f.value}>Válido até: {new Date(budget.validUntil).toLocaleString('pt-PT')}</Text> : null}{budget.notes ? <Text style={f.muted}>{budget.notes}</Text> : null}<Text style={f.status}>Estado: {status ?? budget.status}</Text>{activeRequest?.approvedBudgetVersion ? <Text style={f.muted}>Versão aprovada: {activeRequest.approvedBudgetVersion}</Text> : null}{activeRequest?.budgetDecisionMessage ? <Text style={f.muted}>{activeRequest.budgetDecisionMessage}</Text> : null}</InfoCard>{status === 'Pendente de aprovação' || !status ? <><PrimaryButton label="Aprovar orçamento" onPress={() => decide('Aprovado')} /><Pressable style={f.outline} onPress={() => decide('Rejeitado')}><Text style={f.remove}>Rejeitar orçamento</Text></Pressable></> : null}</>}</FlowShell>;
}

const successUi = StyleSheet.create({ overlay: { flex: 1, backgroundColor: 'rgba(0,0,0,0.48)', alignItems: 'center', justifyContent: 'center', padding: 22 }, card: { width: '100%', maxWidth: 380, borderRadius: 20, backgroundColor: '#fff', padding: 21, alignItems: 'center', gap: 13 }, icon: { width: 58, height: 58, borderRadius: 29, alignItems: 'center', justifyContent: 'center', backgroundColor: '#EAF7F0' }, check: { color: '#188568', fontSize: 31, fontWeight: '800' }, title: { color: '#17191D', fontSize: 18, lineHeight: 23, textAlign: 'center', fontWeight: '900' }, copy: { color: '#69717A', fontSize: 12, textAlign: 'center', lineHeight: 18 }, full: { width: '100%' } });

const f = StyleSheet.create({ safe: { flex: 1, backgroundColor: '#fff' }, header: { height: 62, marginTop: 18, marginHorizontal: 14, flexDirection: 'row', alignItems: 'center', borderBottomWidth: 1, borderColor: '#ECEDEF' }, back: { width: 34, height: 34, borderRadius: 17, alignItems: 'center', justifyContent: 'center', backgroundColor: '#F2F3F4' }, headerTitle: { flex: 1, marginHorizontal: 15, textAlign: 'center', color: '#16181B', fontSize: 16, fontWeight: '800' }, side: { width: 34 }, content: { paddingHorizontal: 18, paddingTop: 14, paddingBottom: 104, gap: 12 }, bottom: { position: 'absolute', bottom: 0, left: 0, right: 0, height: 68, backgroundColor: '#fff', borderTopWidth: 1, borderColor: '#E4E6E9', flexDirection: 'row', justifyContent: 'space-around', alignItems: 'center' }, navItem: { alignItems: 'center', gap: 2 }, navLabel: { color: '#959BA3', fontSize: 9 }, subtitle: { color: '#555D67', fontSize: 13, lineHeight: 19 }, demo: { color: '#858D96', fontSize: 10, lineHeight: 15, fontStyle: 'italic' }, demoBadge: { color: '#B36316', backgroundColor: '#FFF3E6', borderRadius: 7, paddingHorizontal: 8, paddingVertical: 5, fontSize: 8, fontWeight: '800' }, card: { borderWidth: 1, borderColor: '#E1E4E8', borderRadius: 15, backgroundColor: '#fff', padding: 14, gap: 10 }, label: { color: '#8A919A', fontSize: 9, fontWeight: '800', letterSpacing: .6 }, cardTitle: { color: '#1C2025', fontSize: 14, fontWeight: '800' }, sectionTitle: { color: '#25292E', fontSize: 14, fontWeight: '800' }, muted: { color: '#858D96', fontSize: 11, lineHeight: 16 }, value: { color: '#343940', fontSize: 11, lineHeight: 16 }, grow: { flex: 1 }, chips: { gap: 7 }, chip: { borderWidth: 1, borderColor: '#E2E5E9', borderRadius: 16, paddingHorizontal: 11, paddingVertical: 7 }, chipActive: { backgroundColor: '#EF1019', borderColor: '#EF1019' }, chipText: { color: '#747C86', fontSize: 10 }, chipTextActive: { color: '#fff', fontWeight: '700' }, providerHead: { flexDirection: 'row', alignItems: 'center', gap: 9 }, companyMark: { width: 42, height: 42, borderRadius: 12, backgroundColor: '#FFF1F2', alignItems: 'center', justifyContent: 'center' }, available: { flexDirection: 'row', alignItems: 'center', gap: 4 }, availableDot: { width: 7, height: 7, borderRadius: 4, backgroundColor: '#1D9B72' }, availableText: { color: '#168361', fontSize: 9, fontWeight: '700' }, twoCols: { flexDirection: 'row', justifyContent: 'space-between' }, tags: { flexDirection: 'row', flexWrap: 'wrap', gap: 5 }, tag: { color: '#65707A', backgroundColor: '#F2F4F5', paddingHorizontal: 8, paddingVertical: 4, borderRadius: 10, fontSize: 9 }, inlineActions: { flexDirection: 'row', justifyContent: 'space-between', gap: 10 }, actionLink: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', paddingVertical: 5 }, actionLinkText: { color: '#EF1019', fontSize: 11, fontWeight: '700' }, redArrow: { color: '#EF1019', fontSize: 20 }, hint: { color: '#777F88', textAlign: 'center', fontSize: 11 }, success: { color: '#19845F', fontSize: 11 }, outline: { minHeight: 46, borderWidth: 1, borderColor: '#D9DDE1', borderRadius: 12, alignItems: 'center', justifyContent: 'center', paddingHorizontal: 12 }, outlineText: { color: '#454B52', fontSize: 12, fontWeight: '700' }, remove: { color: '#E31B25', fontSize: 11, fontWeight: '700' }, compareLine: { borderTopWidth: 1, borderColor: '#F0F1F3', paddingTop: 8, gap: 3 }, compareValue: { fontWeight: '700' }, sectionHead: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }, map: { minHeight: 92, borderRadius: 13, backgroundColor: '#F0F2F2', alignItems: 'center', justifyContent: 'center', gap: 6, padding: 12 }, notice: { color: '#7C5C20', backgroundColor: '#FFF8E8', borderRadius: 12, padding: 12, fontSize: 11, lineHeight: 16 }, timeline: { paddingLeft: 4 }, timelineRow: { minHeight: 40, flexDirection: 'row', alignItems: 'flex-start', gap: 9 }, timelineDot: { width: 11, height: 11, borderRadius: 6, marginTop: 3, borderWidth: 2, borderColor: '#C7CCD2', backgroundColor: '#fff' }, timelineDotActive: { borderColor: '#EF1019', backgroundColor: '#EF1019' }, timelineRule: { position: 'absolute', left: 5, top: 14, bottom: -3, width: 1, backgroundColor: '#D9DDE1' }, timelineRuleActive: { backgroundColor: '#EF1019' }, timelineCopy: { flex: 1, paddingBottom: 10 }, timelineTitle: { color: '#858C95', fontSize: 11 }, timelineTitleActive: { color: '#292D32', fontWeight: '800' }, timelineDescription: { color: '#858C95', fontSize: 10, marginTop: 3 }, timelineIndex: { color: '#EF1019', fontSize: 9, fontWeight: '700' }, disabled: { opacity: .55 }, simulate: { alignSelf: 'center', paddingVertical: 8 }, simulateText: { color: '#818992', fontSize: 10, textDecorationLine: 'underline' }, input: { minHeight: 44, borderWidth: 1, borderColor: '#DBDFE3', borderRadius: 11, paddingHorizontal: 11, color: '#25292E', fontSize: 12 }, multiline: { minHeight: 82, textAlignVertical: 'top', paddingTop: 10 }, checkRow: { minHeight: 35, flexDirection: 'row', alignItems: 'center', gap: 9 }, checkbox: { width: 18, height: 18, borderRadius: 5, borderWidth: 1, borderColor: '#C8CDD3', alignItems: 'center', justifyContent: 'center' }, checkboxActive: { backgroundColor: '#EF1019', borderColor: '#EF1019' }, checkboxText: { color: '#fff', fontSize: 11 }, fieldLabel: { color: '#343940', fontSize: 11, fontWeight: '700' }, budgetRow: { flexDirection: 'row', alignItems: 'center', borderBottomWidth: 1, borderColor: '#F0F1F3', paddingBottom: 8, gap: 8 }, total: { borderTopWidth: 1, borderColor: '#E7E9EC', paddingTop: 11, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }, totalValue: { color: '#EF1019', fontSize: 16, fontWeight: '900' }, totalCard: { backgroundColor: '#FFF0F1', borderRadius: 15, alignItems: 'center', padding: 18, gap: 6 }, totalCaption: { color: '#9C4448', fontSize: 9, fontWeight: '800' }, totalHero: { color: '#EF1019', fontSize: 24, fontWeight: '900' }, status: { color: '#B87517', fontSize: 11, fontWeight: '800' }, decisionChoice: { flex: 1, minHeight: 45, borderWidth: 1, borderColor: '#DDE1E5', borderRadius: 12, alignItems: 'center', justifyContent: 'center', paddingHorizontal: 7 }, decisionActive: { borderColor: '#EF1019', backgroundColor: '#FFF1F2' }, decisionText: { color: '#343940', fontSize: 10, fontWeight: '700' } });
