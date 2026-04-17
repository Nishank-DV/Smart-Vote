var config = {
    content: ["./index.html", "./src/**/*.{ts,tsx}"],
    theme: {
        extend: {
            colors: {
                slateDeep: "#0D1B2A",
                ink: "#132A3E",
                tealTrust: "#0B8F8F",
                mintSignal: "#7ED6B0",
                auditBlue: "#3A7CA5",
                paper: "#F4F8FB",
            },
            fontFamily: {
                heading: ["'Space Grotesk'", "sans-serif"],
                body: ["'Manrope'", "sans-serif"],
            },
            boxShadow: {
                soft: "0 12px 30px -16px rgba(13, 27, 42, 0.45)",
            },
            backgroundImage: {
                "mesh-grid": "radial-gradient(circle at 20% 20%, rgba(126,214,176,0.28), transparent 32%), radial-gradient(circle at 80% 10%, rgba(58,124,165,0.22), transparent 30%), linear-gradient(135deg, #0D1B2A 0%, #132A3E 100%)",
            },
        },
    },
    plugins: [],
};
export default config;
