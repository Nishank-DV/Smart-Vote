import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import type { ReactNode } from "react";
import { describe, expect, it, vi } from "vitest";

import { ReceiptVerificationPage } from "../src/pages/ReceiptVerificationPage";

const mockApiRequest = vi.fn();

vi.mock("../src/auth/AuthContext", () => ({
  useAuth: () => ({
    token: "test-token",
    user: {
      id: "user-1",
      email: "voter@example.com",
      full_name: "Test Voter",
      role: "voter",
      is_active: true,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    },
    loading: false,
    login: vi.fn(),
    logout: vi.fn(),
  }),
}));

vi.mock("../src/components/layout/DashboardShell", () => ({
  DashboardShell: ({ children }: { children: ReactNode }) => <div>{children}</div>,
}));

vi.mock("../src/lib/api", () => ({
  apiRequest: (...args: unknown[]) => mockApiRequest(...args),
}));

describe("ReceiptVerificationPage", () => {
  it("submits receipt verification and shows success message", async () => {
    mockApiRequest.mockResolvedValueOnce({
      election_id: "election-1",
      transaction_receipt_hash: "receipt-123",
      exists_in_ledger: true,
      chain_index: 0,
      submitted_at: new Date().toISOString(),
      message: "Receipt is present in the election ledger.",
    });

    render(<ReceiptVerificationPage />);

    fireEvent.change(screen.getByPlaceholderText("Election ID"), { target: { value: "election-1" } });
    fireEvent.change(screen.getByPlaceholderText("Transaction receipt hash"), { target: { value: "receipt-123" } });
    fireEvent.click(screen.getByText("Verify Receipt"));

    await waitFor(() => {
      expect(screen.getByText("Receipt is present in the election ledger.")).toBeInTheDocument();
    });
  });
});
