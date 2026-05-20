# Quick Setup Script
# Run this to get started quickly

echo "🚀 CareerGraph Wiki Quick Setup"
echo "================================"
echo ""

# Check Python
echo "✓ Checking Python..."
python3 --version

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cp .env.example .env
fi

echo ""
echo "📝 Next steps:"
echo "1. Get a NEW GitHub token from: https://github.com/settings/tokens"
echo "   - Select scopes: repo, read:user, user:email"
echo "   - Copy the token (starts with ghp_)"
echo ""
echo "2. Edit .env and add your token:"
echo "   GITHUB_TOKEN=ghp_your_new_token_here"
echo ""
echo "3. (Optional) Add NVIDIA API key from: https://build.nvidia.com"
echo "   NVIDIA_API_KEY=nvapi_your_key_here"
echo ""
echo "4. Then run: python apps/api/scripts/sync_github_wiki.py"
echo ""
