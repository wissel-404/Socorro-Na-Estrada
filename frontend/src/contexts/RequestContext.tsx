import React, { createContext, useContext, useState, type PropsWithChildren } from 'react';
import type { RequestDraft } from '../screens/RequestFlowScreens';

export const requestStatuses = [
  'Pedido recebido',
  'Prestador seleccionado',
  'Prestador atribuído',
  'Prestador a caminho',
  'Prestador chegou ao local',
  'Atendimento em curso',
  'Atendimento concluído',
] as const;
export type RequestStatusIndex = 0 | 1 | 2 | 3 | 4 | 5 | 6;
export type PaymentStatus = 'pending' | 'proof_submitted' | 'awaiting_confirmation' | 'confirmed' | 'paid' | 'rejected' | 'not_completed';
export type RequestPayment = { status: PaymentStatus; receiptNumber?: string; amount?: number; paidAt?: number; proofUri?: string; method?: string; instructions?: string; reference?: string; updatedAt?: number };
export type RequestReview = { target: 'company' | 'employee'; overall: number; dimensions: Record<string, number>; comment: string; submittedAt: number };
export type OccurrenceStatus = 'Submetida' | 'Em análise' | 'A aguardar esclarecimentos' | 'Resolvida' | 'Encerrada';
export type CustomerOccurrence = { id: string; requestId?: string; kind: 'Reclamação' | 'Denúncia'; category: string; involvedParty: string; description: string; attachments: string[]; createdAt: number; status: OccurrenceStatus; adminResponse?: string };
export type ActiveRequest = {
  requestId: string;
  request: RequestDraft;
  providerId: string;
  providerName: string;
  statusIndex: RequestStatusIndex;
  createdAt: number;
  updatedAt: number;
  cancelledAt?: number;
  budgetStatus?: 'Pendente de aprovação' | 'Aprovado' | 'Rejeitado';
  budget?: RequestBudget;
  approvedBudgetVersion?: number;
  budgetDecisionMessage?: string;
  assignedProvider?: { id: string; name: string; specialty?: string; phone?: string };
  providerLocation?: { latitude: number; longitude: number; recordedAt: number };
  etaMinutes?: number;
  travelStatus?: 'not_started' | 'en_route' | 'arrived';
  payment?: RequestPayment;
  qrPayload?: string;
  qrExpiresAt?: number;
  qrStatus?: 'A aguardar leitura' | 'QR Code válido' | 'QR Code inválido' | 'QR Code expirado' | 'Atendimento já validado' | 'Erro de validação';
  qrValidatedAt?: number;
  providerMarkedComplete?: boolean;
  completionStatus?: 'pending' | 'confirmed' | 'disputed';
  completionIssue?: string;
  completedAt?: number;
  reviews?: RequestReview[];
};
export type RequestBudget = {
  id: string;
  version: number;
  diagnosis: string;
  recommendedService: string;
  items: { name: string; quantity: number; unitPrice: number }[];
  serviceSubtotal?: number;
  materialsSubtotal?: number;
  travelSubtotal?: number;
  total: number;
  issuedAt: string;
  validUntil?: string;
  notes?: string;
  status: 'Pendente de aprovação' | 'Aprovado' | 'Rejeitado';
};
export type RequestNotice = { id: string; message: string; createdAt: number };
type RequestContextValue = {
  activeRequest: ActiveRequest | null;
  completedRequests: ActiveRequest[];
  cancelledRequests: ActiveRequest[];
  occurrences: CustomerOccurrence[];
  notices: RequestNotice[];
  createRequest: (request: Omit<ActiveRequest, 'statusIndex' | 'createdAt' | 'updatedAt'>) => void;
  updateStatus: (requestId: string, statusIndex: RequestStatusIndex) => void;
  updateTracking: (requestId: string, update: Pick<ActiveRequest, 'assignedProvider' | 'providerLocation' | 'etaMinutes' | 'travelStatus'>) => void;
  updatePayment: (requestId: string, payment: RequestPayment) => void;
  validateQr: (requestId: string, scannedPayload: string) => ActiveRequest['qrStatus'];
  confirmServiceCompletion: (requestId: string, confirmed: boolean, issue?: string) => void;
  submitReviews: (requestId: string, reviews: Omit<RequestReview, 'submittedAt'>[]) => boolean;
  submitOccurrence: (occurrence: Omit<CustomerOccurrence, 'id' | 'createdAt' | 'status'>) => void;
  updateRequest: (requestId: string, request: Partial<RequestDraft>) => void;
  changeProvider: (requestId: string, providerId: string, providerName: string) => void;
  setBudgetStatus: (requestId: string, status: NonNullable<ActiveRequest['budgetStatus']>) => void;
  setBudget: (requestId: string, budget: RequestBudget) => void;
  cancelRequest: (requestId: string) => void;
  clearNotices: () => void;
};
const RequestContext = createContext<RequestContextValue | undefined>(undefined);

export function RequestProvider({ children }: PropsWithChildren) {
  const [activeRequest, setActiveRequest] = useState<ActiveRequest | null>(null);
  const [completedRequests, setCompletedRequests] = useState<ActiveRequest[]>([]);
  const [cancelledRequests, setCancelledRequests] = useState<ActiveRequest[]>([]);
  const [occurrences, setOccurrences] = useState<CustomerOccurrence[]>([]);
  const [notices, setNotices] = useState<RequestNotice[]>([]);
  const addNotice = (message: string) => setNotices((current) => [{ id: `${Date.now()}-${current.length}`, message, createdAt: Date.now() }, ...current]);
  const createRequest: RequestContextValue['createRequest'] = (request) => {
    const now = Date.now();
    const active: ActiveRequest = { ...request, statusIndex: 1, createdAt: now, updatedAt: now };
    setActiveRequest(active);
    addNotice('A tua solicitação foi recebida e está a ser encaminhada para a empresa seleccionada.');
  };
  const updateStatus: RequestContextValue['updateStatus'] = (requestId, statusIndex) => {
    if (!activeRequest || activeRequest.requestId !== requestId) return;
    if (statusIndex === 6 && activeRequest.completionStatus !== 'confirmed') {
      setActiveRequest({ ...activeRequest, providerMarkedComplete: true, updatedAt: Date.now() });
      addNotice('O prestador marcou o serviço como concluído. Confirma a conclusão antes de fechar o atendimento.');
      return;
    }
    const updated = { ...activeRequest, statusIndex, updatedAt: Date.now() };
    if (statusIndex === 6) {
      setCompletedRequests((items) => [updated, ...items]);
      setActiveRequest(null);
      addNotice('O atendimento foi concluído.');
      return;
    }
    setActiveRequest(updated);
    addNotice(statusIndex === 2 ? 'Um prestador foi atribuído ao teu atendimento.' : statusIndex === 3 ? 'O prestador já está a caminho.' : statusIndex === 4 ? 'O prestador chegou ao local.' : statusIndex === 5 ? 'O atendimento está em curso.' : 'A empresa está a processar o teu pedido.');
  };
  const updateRequest: RequestContextValue['updateRequest'] = (requestId, request) => setActiveRequest((current) => current?.requestId === requestId ? { ...current, request: { ...current.request, ...request }, updatedAt: Date.now() } : current);
  const updateTracking: RequestContextValue['updateTracking'] = (requestId, update) => setActiveRequest((current) => current?.requestId === requestId ? { ...current, ...update, updatedAt: Date.now() } : current);
  const updatePayment: RequestContextValue['updatePayment'] = (requestId, payment) => {
    const updatedAt = Date.now();
    setActiveRequest((current) => current?.requestId === requestId ? { ...current, payment, updatedAt } : current);
    setCompletedRequests((items) => items.map((item) => item.requestId === requestId ? { ...item, payment, updatedAt } : item));
    setCancelledRequests((items) => items.map((item) => item.requestId === requestId ? { ...item, payment, updatedAt } : item));
  };
  const validateQr: RequestContextValue['validateQr'] = (requestId, scannedPayload) => {
    if (!activeRequest || activeRequest.requestId !== requestId) return 'Erro de validação';
    if (activeRequest.qrValidatedAt) return 'Atendimento já validado';
    if (!activeRequest.qrPayload) return 'Erro de validação';
    if (activeRequest.qrExpiresAt && activeRequest.qrExpiresAt < Date.now()) {
      setActiveRequest({ ...activeRequest, qrStatus: 'QR Code expirado', updatedAt: Date.now() });
      return 'QR Code expirado';
    }
    if (scannedPayload !== activeRequest.qrPayload) {
      setActiveRequest({ ...activeRequest, qrStatus: 'QR Code inválido', updatedAt: Date.now() });
      return 'QR Code inválido';
    }
    setActiveRequest({ ...activeRequest, qrStatus: 'QR Code válido', qrValidatedAt: Date.now(), updatedAt: Date.now() });
    addNotice(`Atendimento ${requestId} validado através de QR Code.`);
    return 'QR Code válido';
  };
  const confirmServiceCompletion: RequestContextValue['confirmServiceCompletion'] = (requestId, confirmed, issue) => {
    if (!activeRequest || activeRequest.requestId !== requestId) return;
    if (!confirmed) {
      setActiveRequest({ ...activeRequest, completionStatus: 'disputed', completionIssue: issue?.trim(), updatedAt: Date.now() });
      addNotice('A conclusão do atendimento ficou pendente de resolução administrativa.');
      return;
    }
    const completed: ActiveRequest = { ...activeRequest, completionStatus: 'confirmed', providerMarkedComplete: true, statusIndex: 6, completedAt: Date.now(), updatedAt: Date.now(), payment: activeRequest.payment ?? { status: 'pending', amount: activeRequest.budget?.total } };
    setCompletedRequests((items) => [completed, ...items]);
    setActiveRequest(null);
    addNotice('A conclusão do atendimento foi confirmada pelo cliente.');
  };
  const submitReviews: RequestContextValue['submitReviews'] = (requestId, reviews) => {
    const current = activeRequest?.requestId === requestId ? activeRequest : completedRequests.find((item) => item.requestId === requestId);
    if (!current || reviews.some((review) => current.reviews?.some((saved) => saved.target === review.target))) return false;
    const saved = reviews.map((review) => ({ ...review, submittedAt: Date.now() }));
    const update = (item: ActiveRequest) => item.requestId === requestId ? { ...item, reviews: [...(item.reviews ?? []), ...saved], updatedAt: Date.now() } : item;
    if (activeRequest?.requestId === requestId) setActiveRequest(update(activeRequest));
    else setCompletedRequests((items) => items.map(update));
    addNotice('A tua avaliação foi enviada.');
    return true;
  };
  const submitOccurrence: RequestContextValue['submitOccurrence'] = (occurrence) => {
    const item: CustomerOccurrence = { ...occurrence, id: `OC-${Date.now().toString().slice(-8)}`, createdAt: Date.now(), status: 'Submetida' };
    setOccurrences((current) => [item, ...current]);
    addNotice(`${item.kind} ${item.id} submetida à administração.`);
  };
  const changeProvider: RequestContextValue['changeProvider'] = (requestId, providerId, providerName) => {
    setActiveRequest((current) => current?.requestId === requestId ? { ...current, providerId, providerName, statusIndex: 1, budgetStatus: undefined, budget: undefined, approvedBudgetVersion: undefined, updatedAt: Date.now() } : current);
    addNotice(`O prestador do pedido ${requestId} foi alterado. A empresa está a processar o pedido.`);
  };
  const setBudgetStatus: RequestContextValue['setBudgetStatus'] = (requestId, budgetStatus) => {
    setActiveRequest((current) => current?.requestId === requestId ? { ...current, budgetStatus, budget: current.budget ? { ...current.budget, status: budgetStatus } : undefined, approvedBudgetVersion: budgetStatus === 'Aprovado' ? current.budget?.version : undefined, budgetDecisionMessage: budgetStatus === 'Rejeitado' ? 'O prestador não pode iniciar os trabalhos. Poderá enviar uma proposta revista ou encerrar o pedido.' : undefined, updatedAt: Date.now() } : current);
    addNotice(budgetStatus === 'Pendente de aprovação' ? 'Foi apresentado um novo orçamento para aprovação.' : `O orçamento foi ${budgetStatus.toLowerCase()}.`);
  };
  const setBudget: RequestContextValue['setBudget'] = (requestId, budget) => {
    setActiveRequest((current) => current?.requestId === requestId ? { ...current, budget, budgetStatus: budget.status, approvedBudgetVersion: undefined, budgetDecisionMessage: undefined, updatedAt: Date.now() } : current);
    addNotice('Foi apresentado um novo orçamento para aprovação.');
  };
  const cancelRequest: RequestContextValue['cancelRequest'] = (requestId) => {
    if (activeRequest?.requestId === requestId) {
      const now = Date.now();
      setCancelledRequests((items) => [{ ...activeRequest, updatedAt: now, cancelledAt: now }, ...items]);
    }
    setActiveRequest((current) => current?.requestId === requestId ? null : current);
    addNotice('O pedido foi cancelado. Já podes solicitar nova assistência.');
  };
  return <RequestContext.Provider value={{ activeRequest, completedRequests, cancelledRequests, occurrences, notices, createRequest, updateStatus, updateTracking, updatePayment, validateQr, confirmServiceCompletion, submitReviews, submitOccurrence, updateRequest, changeProvider, setBudgetStatus, setBudget, cancelRequest, clearNotices: () => setNotices([]) }}>{children}</RequestContext.Provider>;
}

export function useRequests(): RequestContextValue {
  const context = useContext(RequestContext);
  if (!context) throw new Error('useRequests must be used within RequestProvider');
  return context;
}
