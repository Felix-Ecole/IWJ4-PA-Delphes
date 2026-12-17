<template>
	<component :is="iconComponent" :size="size" :stroke-width="strokeWidth" :class="customClass" />
</template>

<script setup lang="ts">
	import { computed, type Component } from 'vue';
	import { Home, Folder, Bell, User, Users, Settings, Check, X, BarChart2, Upload, Search, LogOut, Plus, ChevronRight, ChevronLeft, Download, FileText, FileSpreadsheet, Clock, Calendar, Layers, DollarSign, Euro, ArrowRight, ArrowLeft, ArrowUpRight, CheckCircle2, XCircle, AlertTriangle, Info, Briefcase, TrendingUp, Inbox, Send, Eye, ShieldCheck, KeyRound } from 'lucide-vue-next';

	interface Props {
		name: string;
		size?: number | string;
		strokeWidth?: number;
		customClass?: string;
	}

	const props = withDefaults(defineProps<Props>(), {
		size: 20,
		strokeWidth: 2,
		customClass: ''
	});

	const iconsMap: Record<string, Component> = {
		'home': Home,
		'folder': Folder,
		'bell': Bell,
		'user': User,
		'users': Users,
		'settings': Settings,
		'check': Check,
		'x': X,
		'chart-bar': BarChart2,
		'barchart': BarChart2,
		'upload': Upload,
		'search': Search,
		'logout': LogOut,
		'signout': LogOut,
		'plus': Plus,
		'chevron-right': ChevronRight,
		'chevron-left': ChevronLeft,
		'download': Download,
		'file-text': FileText,
		'file-spreadsheet': FileSpreadsheet,
		'clock': Clock,
		'calendar': Calendar,
		'layers': Layers,
		'dollar-sign': DollarSign,
		'euro': Euro,
		'arrow-right': ArrowRight,
		'arrow-left': ArrowLeft,
		'arrow-up-right': ArrowUpRight,
		'check-circle': CheckCircle2,
		'x-circle': XCircle,
		'alert-triangle': AlertTriangle,
		'info': Info,
		'briefcase': Briefcase,
		'trending': TrendingUp,
		'inbox': Inbox,
		'send': Send,
		'eye': Eye,
		'shield': ShieldCheck,
		'key': KeyRound
	};

	const iconComponent = computed(() => {
		return iconsMap[props.name.toLowerCase()] || FileText;
	});
</script>
