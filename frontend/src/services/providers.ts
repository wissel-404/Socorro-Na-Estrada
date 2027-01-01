export type ProviderProfile = {
  id: string;
  name: string;
  approved: boolean;
  active: boolean;
  available: boolean;
  eligibleEmployeesAvailable: boolean;
  services: string[];
  rating?: number;
  reviewCount?: number;
  distanceKm?: number;
  etaMinutes?: number;
  priceMode: 'fixed' | 'estimate' | 'after_diagnosis';
  configuredPrice?: number;
  pricingByService?: Record<string, { mode: 'fixed' | 'estimate' | 'after_diagnosis'; amount?: number }>;
  assignedWorker?: string;
  specialty: string;
};

// Local catalog shaped like the future API response; volatile service metrics stay absent.
export const providers: ProviderProfile[] = [
  {
    id: 'lambauto-assistencia',
    name: 'Lambauto Assistência',
    approved: true,
    active: true,
    available: true,
    eligibleEmployeesAvailable: true,
    services: ['Pneus', 'Bateria', 'Reboque', 'Mecânica', 'Electricidade', 'Combustível'],
    priceMode: 'after_diagnosis',
    specialty: 'Assistência rodoviária',
  },
];

export function getProvider(id: string): ProviderProfile {
  return providers.find((provider) => provider.id === id) ?? providers[0]!;
}

export function getEligibleProviders(problems: string[]): ProviderProfile[] {
  const services = [...new Set(problems.flatMap((problem) => {
    const normalized = problem.toLowerCase();
    if (normalized.includes('pneu')) return ['Pneus'];
    if (normalized.includes('bateria')) return ['Bateria'];
    if (normalized.includes('reboque')) return ['Reboque'];
    if (normalized.includes('eléctrico') || normalized.includes('elétrico')) return ['Electricidade'];
    if (normalized.includes('mecânica')) return ['Mecânica'];
    if (normalized.includes('combustível')) return ['Combustível'];
    return [];
  }))];
  return providers.filter((provider) => provider.approved && provider.active && provider.available && provider.eligibleEmployeesAvailable && services.every((service) => provider.services.includes(service)));
}

export function formatKwanzas(value?: number): string | null {
  return value === undefined ? null : `${value.toLocaleString('pt-PT', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} Kz`;
}

export function getRequestPrice(provider: ProviderProfile, problems: string[]): { mode: 'fixed' | 'estimate' | 'after_diagnosis'; amount?: number } {
  const keys = [...new Set(problems.map((problem) => {
    const normalized = problem.toLowerCase();
    if (normalized.includes('pneu')) return 'Pneus';
    if (normalized.includes('bateria')) return 'Bateria';
    if (normalized.includes('reboque')) return 'Reboque';
    if (normalized.includes('eléctrico') || normalized.includes('elétrico')) return 'Electricidade';
    if (normalized.includes('mecânica')) return 'Mecânica';
    if (normalized.includes('combustível')) return 'Combustível';
    return 'Não identificado';
  }))];
  const prices = keys.map((key) => provider.pricingByService?.[key] ?? (provider.configuredPrice !== undefined ? { mode: provider.priceMode, amount: provider.configuredPrice } : key === 'Não identificado' ? { mode: 'after_diagnosis' as const } : undefined));
  if (!prices.length || prices.some((price) => !price)) return { mode: 'after_diagnosis' };
  const known = prices.filter((price): price is NonNullable<typeof price> => !!price);
  if (known.every((price) => price.mode === 'fixed' && price.amount !== undefined)) return { mode: 'fixed', amount: known.reduce((sum, price) => sum + price.amount!, 0) };
  if (known.length === 1) return known[0]!;
  if (known.some((price) => price.mode === 'after_diagnosis')) return { mode: 'after_diagnosis' };
  if (known.every((price) => price.amount !== undefined)) return { mode: 'estimate', amount: known.reduce((sum, price) => sum + price.amount!, 0) };
  return { mode: 'after_diagnosis' };
}
