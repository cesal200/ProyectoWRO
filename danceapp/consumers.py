import json
from channels.generic.websocket import AsyncWebsocketConsumer

class VoiceConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_group_name = 'voice_control'
        
        # Unir al cliente (ya sea el script Python o la página web) al grupo común
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        # Salir del grupo al desconectarse
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        """Recibe el comando JSON enviado por el script de Python"""
        data = json.loads(text_data)
        comando = data.get('comando')
        
        # Reenviar el comando a todo el grupo (para que lo escuche el navegador)
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'voice_command',
                'comando': comando
            }
        )

    async def voice_command(self, event):
        """Este método envía el comando directo a las páginas web conectadas"""
        comando = event['comando']
        await self.send(text_data=json.dumps({
            'comando': comando
        }))