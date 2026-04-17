import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { LoginPage } from "../src/pages/LoginPage";

const mockApiRequest = vi.fn();
const mockLogin = vi.fn();

vi.mock("../src/auth/AuthContext", () => ({
  useAuth: () => ({
    user: null,
    loading: false,
    token: null,
    login: mockLogin,
    logout: vi.fn(),
  }),
}));

vi.mock("../src/components/layout/Footer", () => ({
  Footer: () => <div />,
}));

vi.mock("../src/components/layout/Navbar", () => ({
  Navbar: () => <div />,
}));

vi.mock("../src/lib/api", () => ({
  API_BASE_URL: "http://localhost:8000/api/v1",
  apiRequest: (...args: unknown[]) => mockApiRequest(...args),
  ApiError: class ApiError extends Error {
    kind: string;
    status?: number;

    constructor(message: string, kind: string, status?: number) {
      super(message);
      this.kind = kind;
      this.status = status;
    }
  },
}));

vi.mock("react-router-dom", async () => {
  const actual = await vi.importActual<typeof import("react-router-dom")>("react-router-dom");
  return {
    ...actual,
    useNavigate: () => vi.fn(),
  };
});

describe("LoginPage", () => {
  it("shows backend reachability warning when health probe fails", async () => {
    mockApiRequest.mockRejectedValueOnce(new Error("network failure"));
    mockLogin.mockResolvedValue({ role: "admin" });

    render(<LoginPage />);

    await waitFor(() => {
      expect(screen.getByText(/backend api is not reachable/i)).toBeInTheDocument();
    });
  });

  it("shows a helpful message when login fails with a network error", async () => {
    mockApiRequest.mockResolvedValueOnce({});
    mockLogin.mockRejectedValue(new Error("Unable to reach the ChainVote backend at http://localhost:8000/api/v1. Check that the API server is running and that the configured API URL is reachable."));

    const { container } = render(<LoginPage />);

    fireEvent.submit(container.querySelector("form") as HTMLFormElement);

    await waitFor(() => {
      expect(screen.getByText(/unable to reach the chainvote backend/i)).toBeInTheDocument();
    });
  });
});
