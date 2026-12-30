/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   cleanup.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: faribeir <faribeir@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/30 13:28:42 by faribeir          #+#    #+#             */
/*   Updated: 2026/12/30 13:28:45 by faribeir         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static void	destroy_dongle(t_dongle *dongle)
{
	pthread_cond_destroy(&dongle->cond);
	pthread_mutex_destroy(&dongle->mutex);
	heap_free(&dongle->queue);
}

void	ft_destroy_sim(t_sim *sim)
{
	while (sim->coders_ready > 0)
	{
		sim->coders_ready--;
		pthread_mutex_destroy(&sim->coders[sim->coders_ready].state_mutex);
	}
	while (sim->dongles_ready > 0)
	{
		sim->dongles_ready--;
		destroy_dongle(&sim->dongles[sim->dongles_ready]);
	}
	free(sim->coders);
	free(sim->dongles);
	sim->coders = NULL;
	sim->dongles = NULL;
	if (sim->mutexes_ready)
	{
		pthread_mutex_destroy(&sim->ticket_mutex);
		pthread_mutex_destroy(&sim->log_mutex);
		pthread_mutex_destroy(&sim->stop_mutex);
		sim->mutexes_ready = 0;
	}
}
