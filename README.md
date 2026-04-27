# Telegram Q&A Bot

A Telegram bot for handling anonymous questions and answers, with admin moderation and voice message support.

## Features

- Users can submit anonymous questions via text or voice messages
- Admins can review and reply to questions
- Supports both text and voice replies from admins
- Tracks pending queries and admin replies
- Error handling and logging

## Tech Stack

- **Language**: Python
- **Framework**: python-telegram-bot
- **Storage**: JSON file for queries

## Installation

1. Clone the repository:
   ```
   git clone https://github.com/Kiru-6816/telegram-qa-bot.git
   cd telegram-qa-bot
   ```

2. Install dependencies:
   ```
   pip install python-telegram-bot
   ```

3. Configure the bot:
   - Edit `config.py` with your bot token and admin IDs

4. Run the bot:
   ```
   python main.py
   ```

## Usage

- Users send questions to the bot
- Admins receive notifications and can reply via inline buttons
- Replies can be text or voice messages

## Project Structure

```
telegram-qa-bot/
├── main.py              # Main bot application
├── config.py            # Configuration settings
├── router.py            # Message routing logic
├── user_module.py       # User interaction handlers
├── admin_module.py      # Admin command handlers
├── error_handler.py     # Error handling
└── queries.json         # Stored queries (auto-generated)
```

## Contributing

Contributions are welcome! Please fork the repository and submit a pull request.

## License

This project is licensed under the MIT License.