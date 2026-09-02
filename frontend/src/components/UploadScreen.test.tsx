import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { UploadScreen } from "./UploadScreen";

describe("UploadScreen", () => {
  it("offers workbook upload and the sample dataset", () => {
    render(<UploadScreen loading={false} error={null} onFile={vi.fn()} onSample={vi.fn()} />);
    expect(screen.getByText("Arraste o Excel para cá")).toBeInTheDocument();
    expect(screen.getByText(/base de demonstração/i)).toBeInTheDocument();
  });

  it("loads the sample when requested", () => {
    const onSample = vi.fn();
    render(<UploadScreen loading={false} error={null} onFile={vi.fn()} onSample={onSample} />);
    fireEvent.click(screen.getByRole("button", { name: /base de demonstração/i }));
    expect(onSample).toHaveBeenCalledOnce();
  });
});
