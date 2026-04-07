export type CardStatus = "In Stock" | "Sold" | "Opened";

export interface CardItem {
  id: number;
  product_name: string;
  status: CardStatus;
  purchase_price: number;
  selling_price: number;
  notes_sourcing?: string | null;
  source_name?: string | null;
  purchase_date?: string | null;
  projected_profit: number;
  total_current_money: number;
}

export interface Dashboard {
  summary: {
    total_capital_invested: number;
    net_position: number;
    projected_portfolio_profit: number;
    in_stock_count: number;
    sold_count: number;
    opened_count: number;
  };
  status_breakdown: Array<{ status: string; count: number }>;
  biggest_movers: Array<{
    product_name: string;
    status: string;
    purchase_price: number;
    selling_price: number;
    projected_profit: number;
  }>;
  source_performance: Array<{
    source: string;
    invested: number;
    projected_profit: number;
    roi_percent: number;
    count: number;
  }>;
  net_position_series: Array<{ date: string; net_position: number }>;
}

export interface PricePoint {
  id: number;
  card_item_id: number;
  price: number;
  source: string;
  captured_at: string;
}
