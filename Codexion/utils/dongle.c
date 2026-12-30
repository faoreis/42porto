/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongle.c                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: faribeir <faribeir@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/30 13:28:52 by faribeir          #+#    #+#             */
/*   Updated: 2026/12/30 13:28:55 by faribeir         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static int	is_ready(t_dongle *dongle, int coder_id)
{
	t_request	*top;

	top = heap_top(&dongle->queue);
	if (top == NULL || top->coder_id != coder_id)
		return (0);
	return (!dongle->in_use && ft_now_ms() >= dongle->available_at);
}

static int	try_take(t_coder *coder)
{
	ft_lock_pair(coder);
	if (is_ready(coder->first, coder->id)
		&& is_ready(coder->second, coder->id))
	{
		heap_pop(&coder->first->queue);
		heap_pop(&coder->second->queue);
		coder->first->in_use = 1;
		coder->second->in_use = 1;
		ft_unlock_pair(coder);
		return (1);
	}
	pthread_mutex_unlock(&coder->second->mutex);
	ft_wait_dongle(coder->first);
	pthread_mutex_unlock(&coder->first->mutex);
	return (0);
}

int	ft_take_dongles(t_coder *coder)
{
	ft_push_requests(coder);
	while (!ft_is_stopped(coder->sim))
	{
		if (try_take(coder))
		{
			ft_log(coder, "has taken a dongle");
			ft_log(coder, "has taken a dongle");
			return (1);
		}
	}
	return (0);
}

static void	release_one(t_dongle *dongle, long cooldown)
{
	pthread_mutex_lock(&dongle->mutex);
	dongle->in_use = 0;
	dongle->available_at = ft_now_ms() + cooldown;
	pthread_cond_broadcast(&dongle->cond);
	pthread_mutex_unlock(&dongle->mutex);
}

void	ft_release_dongles(t_coder *coder)
{
	long	cooldown;

	cooldown = coder->sim->params.dongle_cooldown;
	release_one(coder->first, cooldown);
	release_one(coder->second, cooldown);
}
