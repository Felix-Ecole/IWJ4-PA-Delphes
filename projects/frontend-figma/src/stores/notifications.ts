import { defineStore } from 'pinia';
import { computed, ref } from 'vue';
import type { NotificationItem } from '@/types';

export const useNotificationsStore = defineStore('notifications', () => {
	const notifications = ref<NotificationItem[]>([]);
	const activeNotification = ref<NotificationItem | null>(null);

	const unreadCount = computed(() => notifications.value.filter((n) => !n.read).length);

	const addNotification = (title: string, message: string) => {
		notifications.value.unshift({
			id: `notif-${Date.now()}`,
			title,
			message,
			date: 'À l’instant',
			read: false
		});
	};

	const markAsRead = (id: string) => {
		const notif = notifications.value.find((n) => n.id === id);
		if (notif) {
			notif.read = true;
			activeNotification.value = notif;
		}
	};

	const markAllAsRead = () => {
		notifications.value.forEach((n) => {
			n.read = true;
		});
	};

	const closeDetail = () => {
		activeNotification.value = null;
	};

	return {
		notifications,
		activeNotification,
		unreadCount,
		addNotification,
		markAsRead,
		markAllAsRead,
		closeDetail
	};
});
